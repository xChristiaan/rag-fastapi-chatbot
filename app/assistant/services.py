import logging
import re
import logging
import re
from typing import Callable

from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama
from sqlmodel.ext.asyncio.session import AsyncSession

from app.assistant.schema import WarehouseQAResponse, WarehouseQuestion, WarehouseSource
from app.auth.schema import UserModel
from app.chat.services import ChatService
from app.config import Config
from app.message.schema import MessageSchema
from app.message.services import MessageService
from app.utility.chat_history import SimpleRedisHistory
from app.utility.search import SearchServices

logger = logging.getLogger(__name__)


def default_llm() -> ChatOllama:
    return ChatOllama(
        model=Config.LLM_MODEL,
        base_url=Config.OLLAMA_HOST,
        temperature=0.01,
        num_predict=1024,
        verbose=True,
        validate_model_on_init=False,
    )


def clean_think_tags(text: str) -> str:
    """Remove <think> and </think> tags and their contents from the text."""
    return re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()


class WarehouseAssistantService:
    def __init__(
        self,
        search_service: SearchServices | None = None,
        chat_service: ChatService | None = None,
        message_service: MessageService | None = None,
        llm_client: ChatOllama | None = None,
        history_factory: Callable[[str], SimpleRedisHistory] | None = None,
    ):
        self.search_service = search_service or SearchServices(
            db=Config.PSYCOPG_CONNECT, vector_table="embedding"
        )
        self.chat_service = chat_service or ChatService()
        self.message_service = message_service or MessageService()
        self.llm_client = llm_client or default_llm()
        self.history_factory = history_factory or (
            lambda session_id: SimpleRedisHistory(
                session_id=session_id, redis_url=Config.REDIS_URL, ttl=3600
            )
        )

        self.system_prompt = (
            "You are a warehouse knowledge assistant that relies strictly on provided SOPs, "
            "safety guidelines, inbound/outbound workflows, and damage handling procedures. "
            "Provide concise, actionable answers for warehouse staff."
        )

    async def _ensure_chat(self, question: WarehouseQuestion, user: UserModel, session: AsyncSession):
        if question.chat_id:
            return await self.chat_service.get_chat_id(str(question.chat_id), session)
        return await self.chat_service.create_new_chat(user=user, session=session)

    async def answer_question(
        self, question: WarehouseQuestion, user: UserModel, session: AsyncSession
    ) -> WarehouseQAResponse:
        chat = await self._ensure_chat(question, user, session)

        history_service = self.history_factory(str(chat.id))

        context_sources = await self.search_service.mmr_search(
            query=question.question, session=session
        )
        context_text = "\n\n".join(
            [f"{src['file_name']}: {src['snippet']}" for src in context_sources]
        )

        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", self.system_prompt + " Use the context verbatim."),
                ("human", "Context:\n{context}\n\nQuestion:\n{question}"),
            ]
        )

        messages = prompt.format_messages(context=context_text, question=question.question)
        response = await self.llm_client.ainvoke(messages)
        answer_text = clean_think_tags(response.content)

        await self.message_service.create_message(
            message=MessageSchema(
                content=question.question,
                role="user",
                chat_id=chat.id,
                user_id=user.id,
            ),
            session=session,
        )

        bot_message = await self.message_service.create_message(
            message=MessageSchema(
                content=answer_text,
                role="bot",
                chat_id=chat.id,
                user_id=user.id,
            ),
            session=session,
            sources=[
                {
                    "document_id": source["document_id"],
                    "snippet": source["snippet"],
                }
                for source in context_sources
            ],
        )

        await history_service.add_message(HumanMessage(content=question.question))
        await history_service.add_message(AIMessage(content=answer_text))

        sources = [
            WarehouseSource(
                doc_id=source["document_id"],
                snippet=source["snippet"],
                filename=source["file_name"],
            )
            for source in context_sources
        ]

        return WarehouseQAResponse(
            answer=answer_text,
            sources=sources,
            chat_id=chat.id,
            message_id=bot_message.id,
        )


assistant_service = WarehouseAssistantService()
