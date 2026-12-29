from sqlalchemy import select, func

from src.infra.database import AsyncSession
from .models import Users
from src.core.logger import get_logger
logger = get_logger(__name__)


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def register(self, user: Users):
        self.session.add(user)
        logger.info(f"注册 {user.username} 成功")

    async def find_user_by_username(self, username: str) -> bool:
        isExist = await self.session.execute(
            select(func.count()).select_from(Users).where(Users.username == username)
        )
        return isExist.scalar_one() > 0

    async def find_user_username(self, username: str) -> Users:
        result = await self.session.execute(
            select(Users).where(Users.username == username)
        )
        return result.scalar_one_or_none()
