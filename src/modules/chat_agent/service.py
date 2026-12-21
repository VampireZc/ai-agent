from langchain_core.messages import HumanMessage
from langgraph.graph.state import CompiledStateGraph
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.sse import ServerSentEvent

from src.modules.chat.exceptions import ChatThreadNotFoundError
from src.modules.chat.repository import chat_repository
from src.modules.chat_agent.schema import ChatRequest


class ChatAgentService:
    def __init__(self, session: AsyncSession, chat_agent: CompiledStateGraph):
        self.repository = chat_repository(session)
        self.chat_agent = chat_agent

    async def chat_steam(
        self,
        user_id: int,
        request: ChatRequest
    ):
        # 校验会话是否属于用户
        isValid = await self.repository.check_chat_by_user(request.thread_id, user_id)
        if isValid is False:
            raise ChatThreadNotFoundError

        # 调用Agent
        # 1、构建输入
        _input = { "messages" : [
                HumanMessage(content=request.message)
            ]
        }
        # 2、构建配置
        config = {
            "configurable": {
                "thread_id": request.thread_id
            }
        }
        # 3、调用Agent SSE输出
        output = await self.chat_agent.astream_events(
            _input,
            config,
            version="v3",
        )

        #4、循环输出
        async for message in output.messages:
           async for text in message.text:
               yield ServerSentEvent(
                   data=text,
                   event="message",
               )
        yield ServerSentEvent(
            data="",
            event="done",
        )

