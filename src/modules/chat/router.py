from typing import Annotated
from uuid import UUID

from langgraph.graph.state import CompiledStateGraph

from src.infra.database import get_session, AsyncSession
from .service import chat_service
from fastapi import APIRouter, Header, Depends, Request
from src.common.func_models import get_service
from .schemas import chat_vo, chat_dto, chat_response

router = APIRouter(prefix="/api/v1/chat-threads", tags=["会话管理接口"])

# 自定义
def get_chat_service(
    request: Request,
    session: AsyncSession = Depends(get_session)
) -> chat_service:
    agent: CompiledStateGraph = request.app.state.agent
    return chat_service(session, agent)

@router.post("",response_model=chat_vo)
async def create_chat(
    user_id: Annotated[int, Header(alias = "X-User-id")],
    request: chat_dto,
    service: chat_service = Depends(get_chat_service)
) -> chat_vo:
    return await service.add_chat(user_id, request.title)


@router.get("/{chat_id}/messages", response_model=chat_response)
async def get_chat(
    chat_id: UUID,
    user_id: Annotated[int, Header(alias="X-User-id")],
    service: chat_service = Depends(get_chat_service)
) -> chat_response:
    return await service.get_chat(chat_id=chat_id, user_id=user_id)


@router.get("", response_model=list[chat_vo])
async def list_by_user(
    user_id: Annotated[int, Header(alias="X-User-id")],
    service: chat_service = Depends(get_chat_service)
) -> list[chat_vo]:
    return await service.get_chat_list(user_id=user_id)

@router.delete("/{chat_id}")
async def delete_chat(
    chat_id: str,
    user_id: Annotated[int, Header(alias="X-User-id")],
    service: chat_service = Depends(get_chat_service)
)-> int:
    return await service.delete_chat(chat_id=chat_id, user_id=user_id)

@router.patch("/{chat_id}")
async def update_chat(
    chat_id: str,
    request: chat_dto,
    user_id: Annotated[int, Header(alias="X-User-id")],
    service: chat_service = Depends(get_chat_service)
)-> int:
    return await service.update_chat(chat_id=chat_id, user_id=user_id, title=request.title)
