from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.auth.dependency import AccessTokenBearer, get_current_user
from app.auth.schema import UserModel
from app.core.session import get_session
from app.main import app


@pytest.fixture(autouse=True)
def clear_overrides():
    app.dependency_overrides = {}
    yield
    app.dependency_overrides = {}


@pytest.fixture
def test_user() -> UserModel:
    return UserModel(
        id=uuid4(),
        username="warehouse-worker",
        last_name="Doe",
        first_name="Jane",
        role="staff",
    )


@pytest.fixture
def client(monkeypatch, test_user: UserModel) -> TestClient:
    async def fake_token_validator(self, token: str | None = None):
        return {"user": {"email": "warehouse@example.com"}}

    async def fake_get_session():
        yield object()

    app.dependency_overrides[get_current_user] = lambda: test_user
    app.dependency_overrides[get_session] = fake_get_session

    monkeypatch.setattr(AccessTokenBearer, "__call__", fake_token_validator)

    return TestClient(app)
