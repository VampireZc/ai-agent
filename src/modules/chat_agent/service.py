from langchain_core.messages import HumanMessage
from langgraph.graph.state import CompiledStateGraph
from langgraph.stream import CustomTransformer, ProtocolEvent
from langgraph.stream.transformers import (
    MessagesTransformer,
    _is_finalized_assistant_message,
)
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.sse import ServerSentEvent
from aiostream import stream as astream

from src.modules.chat.exceptions import ChatThreadNotFoundError
from src.modules.chat.repository import chat_repository
from src.modules.chat_agent.schema import ChatRequest


class AllMessagesTransformer(MessagesTransformer):
    """捕获父图及所有子图的消息流"""

    _native = False

    def init(self):
        return {"all_messages": self._log}

    def process(self, event: ProtocolEvent) -> bool:
        if event["method"] != "messages" or self._scope_list:
            return True

        payload, metadata = event["params"]["data"]
        node = metadata.get("langgraph_node") if metadata else None
        run_id = str(metadata.get("run_id", "")) if metadata else ""

        if isinstance(payload, dict) and "event" in payload:
            self._route_protocol_event(payload, run_id=run_id, node=node)
        elif _is_finalized_assistant_message(payload):
            self._route_whole_message(payload, node=node)
        return True


class AllCustomTransformer(CustomTransformer):
    """捕获父图及所有子图的 custom 事件"""

    def process(self, event: ProtocolEvent) -> bool:
        if event["method"] != "custom" or self._scope_list:
            return True
        self._log.push(event["params"]["data"])
        return True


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
        async with await self.chat_agent.astream_events(
            _input,
            config,
            version="v3",
            transformers=[AllMessagesTransformer, AllCustomTransformer]
        ) as output:

            # 2.3.只读取消息中的文本增量（包含父图与子图）
            async def stream_messages():
                async for message in output.extensions['all_messages']:
                    async for text in message.text:
                        yield ServerSentEvent(data=text, event="message")

            # 2.4.判断是否有custom事件（包含父图与子图）
            async def stream_custom():
                async for event in output.extensions['custom']:
                    if isinstance(event, dict) and event.get('type') == 'additional_info':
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

