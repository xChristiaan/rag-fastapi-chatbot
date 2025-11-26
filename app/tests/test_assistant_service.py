from types import SimpleNamespace
from uuid import UUID, uuid4

import pytest

from app.assistant.schema import WarehouseQuestion
from app.assistant.services import WarehouseAssistantService, clean_think_tags
from app.auth.schema import UserModel


def test_clean_think_tags_strips_content():
    response = clean_think_tags("<think>steps</think>Final answer")
    assert response == "Final answer"


@pytest.mark.asyncio
async def test_answer_question_compiles_sources_and_history():
    class FakeSearch:
        async def mmr_search(self, query, session):
            return [
                {
                    "document_id": uuid4(),
                    "snippet": "Always inspect pallets",
                    "file_name": "damaged-pallet.pdf",
                }
            ]

    class FakeChatService:
        def __init__(self):
            self.last_id = uuid4()

        async def create_new_chat(self, user, session):
            return SimpleNamespace(id=self.last_id)

        async def get_chat_id(self, chat_id, session):
            return SimpleNamespace(id=UUID(chat_id))

    class FakeMessageService:
        def __init__(self):
            self.records: list[dict] = []

        async def create_message(self, message, session, sources=None):
            self.records.append({"content": message.content, "sources": sources})
            return SimpleNamespace(id=uuid4())

    histories: dict[str, SimpleNamespace] = {}

    class FakeHistory:
        def __init__(self):
            self.messages = []

        async def add_message(self, message):
            self.messages.append(message.content)

    def history_factory(session_id: str):
        history = FakeHistory()
        histories[session_id] = history
        return history

    class FakeLLM:
        async def ainvoke(self, messages):
            return SimpleNamespace(content="<think>irrelevant</think>Use the SOP")

    assistant = WarehouseAssistantService(
        search_service=FakeSearch(),
        chat_service=FakeChatService(),
        message_service=FakeMessageService(),
        llm_client=FakeLLM(),
        history_factory=history_factory,
    )

    user = UserModel(
        id=uuid4(),
        username="worker",
        last_name="Doe",
        first_name="Jane",
        role="staff",
    )
    question = WarehouseQuestion(question="How to handle damaged pallets?")

    response = await assistant.answer_question(question, user=user, session=object())

    assert response.answer == "Use the SOP"
    assert len(response.sources) == 1
    assert response.sources[0].filename == "damaged-pallet.pdf"
    assert str(response.chat_id) in histories
    assert histories[str(response.chat_id)].messages == [
        "How to handle damaged pallets?",
        "Use the SOP",
    ]
