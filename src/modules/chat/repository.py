from uuid import UUID
from sqlalchemy import select, delete, update, func

from src.infra.database import AsyncSession
from .models import ChatThreads

class chat_repository:
    def __init__(self, session: AsyncSession):
        self.session = session

    #增
    async def add(
        self,
        chat_resp: ChatThreads
    )-> None:
        self.session.add(chat_resp)

    #查
    async def detail(self, chat_id: str, user_id: int) -> ChatThreads:
        rows = await self.session.execute(
            select(ChatThreads).where(ChatThreads.id == chat_id, ChatThreads.user_id == user_id)
        )
        return rows.scalar_one()

    #列表
    async def list_by_user(self, user_id: int) -> list[ChatThreads]:
        result = await self.session.scalars(
            select(ChatThreads).where(ChatThreads.user_id == user_id)
            .order_by(
                ChatThreads.updated_at.desc(),
                ChatThreads.created_at.desc()
            )
        )
        return list(result.all())

    #删除
    async def delete_chat(self, chat_id: str, user_id: int) -> int:
        id_ = await self.session.execute(
            delete(ChatThreads).where(
                ChatThreads.id == chat_id,
                ChatThreads.user_id == user_id
            )
        )
        return id_.rowcount

    #修改
    async def update_chat(
        self,
        chat_id: str,
        user_id: int,
        title: str
    ) -> int:
        rows = await self.session.execute(
            update(ChatThreads).where(
                ChatThreads.id == chat_id,
                ChatThreads.user_id == user_id
            ).values(title=title)
        )
        return rows.rowcount

    #查询会话名称是否存在
    async def check_chat_title(self, title: str, user_id: int) -> bool:
        r = await self.session.execute(
            select(func.count()).select_from(ChatThreads).where(
                ChatThreads.title == title,
                ChatThreads.user_id == user_id
            )
        )
        return r.scalar_one() > 0

    #根据会话ID与用户ID查询
    async def check_chat_by_user(self, chat_id: UUID, user_id: int) -> bool:
        r = await self.session.execute(
            select(func.count()).select_from(ChatThreads).where(
                ChatThreads.id == chat_id,
                ChatThreads.user_id == user_id
            )
        )
        return r.scalar_one() > 0
