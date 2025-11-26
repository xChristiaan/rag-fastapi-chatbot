from uuid import UUID
from pydantic import BaseModel, Field
from app.message.schema import MessageSourceResponse


class WarehouseQuestion(BaseModel):
    question: str = Field(..., description="Question about warehouse SOPs")
    chat_id: UUID | None = None


class WarehouseSource(BaseModel):
    doc_id: UUID
    filename: str
    snippet: str


class WarehouseQAResponse(BaseModel):
    answer: str
    sources: list[WarehouseSource]
    chat_id: UUID
    message_id: UUID
