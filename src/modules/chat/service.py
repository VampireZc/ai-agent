from langchain_core.messages import HumanMessage, AIMessage
from langgraph.graph.state import CompiledStateGraph
from uuid import UUID

from .repository import chat_repository
from src.infra.database import AsyncSession
from src.modules.chat.exceptions import ChatThreadISEXISTSError, ChatThreadNotFoundError
from .models import ChatThreads
from .schemas import chat_response, chat_his_response


# 创建会话服务
class chat_service:
    def __init__(self, session: AsyncSession, agent: CompiledStateGraph):
        self.session = session
        self.chat_repo = chat_repository(session)
        self.agent = agent

    # 添加会话
    async def add_chat(
        self,
        user_id: int,
        title: str
    ):
        async with self.session.begin():
            chat = ChatThreads(user_id=user_id, title=title)
            await self.chat_repo.add(chat)
            return chat

    # 获取会话
    async def get_chat(
        self,
        chat_id: UUID,
        user_id: int
    )-> chat_response:

        isValid = await self.chat_repo.check_chat_by_user(chat_id, user_id)
        if isValid is False:
            raise ChatThreadNotFoundError

        #会话快照
        config = {"configurable": {"thread_id": str(chat_id)}}
        snapshot = await self.agent.aget_state(config)

        role_map = {
            HumanMessage: "user",
            AIMessage: "assistant"
        }

        messages = []
        for message in snapshot.values.get("messages", []):
            role = role_map.get(type(message))
            if role and message.text:
                messages.append(
                   chat_his_response(
                       role=role, content=message.text
                   )
               )

        return chat_response(
            thread_id=chat_id, messages=messages
        )

    # 获取用户会话列表
    async def get_chat_list(self, user_id: int):
        return await self.chat_repo.list_by_user(user_id)

    # 删除会话
    async def delete_chat(self, chat_id: str, user_id: int) -> int:
        isValid = await self.chat_repo.check_chat_by_user(chat_id, user_id)
        if isValid is False:
            raise ChatThreadNotFoundError

        async with self.session.begin():
            # 删除会话快照
            await self.agent.checkpointer.adelete_thread(chat_id)
            # 删除会话
            return await self.chat_repo.delete_chat(chat_id, user_id)

    # 更新会话
    async def update_chat(
        self,
        chat_id: str,
        user_id: int,
        title: str
    ) -> int:
        async with self.session.begin():
            is_exists = await self.chat_repo.check_chat_title(title, user_id)
            if is_exists:
                raise ChatThreadISEXISTSError
            return await self.chat_repo.update_chat(chat_id, user_id, title)
