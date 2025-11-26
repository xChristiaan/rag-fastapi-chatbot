from datetime import datetime
from pydantic import BaseModel
from uuid import UUID


class MessageSchema(BaseModel):
    content: str
    role: str
    chat_id: UUID
    user_id: UUID | None = None


class MessageResponse(MessageSchema):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MessageSourceResponse(BaseModel):
    document_id: UUID
    snippet: str


class QAResponse(BaseModel):
    answer: str
    sources: list[MessageSourceResponse]
    chat_id: UUID
    message_id: UUID
