from uuid import uuid4

import pytest

import app.assistant.routes as assistant_routes
from app.assistant.schema import WarehouseQAResponse
from app.assistant.services import WarehouseAssistantService


class FakeAssistant(WarehouseAssistantService):
    async def answer_question(self, question, user, session):
        return WarehouseQAResponse(
            answer="Stacked response",
            sources=[],
            chat_id=uuid4(),
            message_id=uuid4(),
        )


@pytest.fixture
def patched_assistant(monkeypatch):
    service = FakeAssistant(
        search_service=None,
        chat_service=None,
        message_service=None,
        llm_client=None,
        history_factory=None,
    )
    monkeypatch.setattr(
        assistant_routes, "assistant_service", service, raising=False
    )
    return service


def test_ask_assistant_returns_payload(client, patched_assistant):
    response = client.post(
        "/v1/assistant/ask",
        json={"question": "How to handle damaged pallets?"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["answer"] == "Stacked response"
    assert body["sources"] == []
    assert "chat_id" in body and "message_id" in body
