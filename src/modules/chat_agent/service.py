from langchain_core.messages import HumanMessage
from langgraph.graph.state import CompiledStateGraph
from langgraph.stream import CustomTransformer
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.sse import ServerSentEvent
from aiostream import stream as astream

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
            transformers=[CustomTransformer]
        )

        # 2.3.只读取消息中的文本增量
        async def stream_messages():
            async for message in output.messages:
                async for text in message.text:
                    yield ServerSentEvent(data=text, event="message")

        # 2.4.判断是否有custom事件
        async def stream_custom():
            async for event in output.extensions['custom']:
                if event.get('type') == 'additional_info':
                    yield ServerSentEvent(
                        data=event.get('data'),
                        event="additional_info"
                    )

        # 2.5.合并Message处理和custom事件处理
        merged = astream.merge(stream_messages(), stream_custom())
        async with merged.stream() as streamer:
            async for event in streamer:
                yield event

        yield ServerSentEvent(
            data="",
            event="done",
        )

