from typing import Annotated
from fastapi import APIRouter, Depends

from app.assistant.schema import WarehouseQuestion, WarehouseQAResponse
from app.assistant.services import assistant_service
from app.auth.dependency import AccessTokenBearer, get_current_user
from app.auth.schema import UserModel
from app.core.dependency import SessionDep

assistant_router = APIRouter()


@assistant_router.post(
    "/ask",
    response_model=WarehouseQAResponse,
    dependencies=[Depends(AccessTokenBearer())],
)
async def ask_assistant(
    payload: WarehouseQuestion,
    session: SessionDep,
    user: Annotated[UserModel, Depends(get_current_user)],
):
    return await assistant_service.answer_question(payload, user=user, session=session)
