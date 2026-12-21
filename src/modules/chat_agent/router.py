from fastapi import APIRouter
from fastapi import Header, Depends, Request
from typing import Annotated

from fastapi.sse import EventSourceResponse
from langgraph.graph.state import CompiledStateGraph

from src.infra.database import AsyncSession, get_session
from .service import ChatAgentService

from .schema import ChatRequest

router = APIRouter(prefix="/api/v1/chat", tags=["与AI对话接口"])

# 获取ChatAgentService
def get_chat_agent_service(
    request: Request,
    session: AsyncSession = Depends(get_session),
)-> ChatAgentService:
    return ChatAgentService(session, request.app.state.agent)


@router.post("", response_class=EventSourceResponse)
async def chat(
    request: ChatRequest,
    user_id: Annotated[int, Header(alias="X-User-Id")],
    chat_service: ChatAgentService = Depends(get_chat_agent_service),
):
    async for msg in chat_service.chat_steam(user_id, request):
        yield msg

