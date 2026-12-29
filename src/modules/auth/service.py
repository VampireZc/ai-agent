from src.infra.database import AsyncSession
from .repository import UserRepository
from .schemas import register_dto, login_response_vo
from .models import Users
from src.core.logger import get_logger
from src.core.security import verify_password, create_access_token, get_current_user_id, hash_password
logger = get_logger(__name__)



class AuthService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = UserRepository(session)

    async def register(self, user: register_dto):
        async with self.session.begin():
            by_username = await self.repo.find_user_by_username(user.username)
            if by_username:
                raise ValueError("用户名已存在")
            new_user = Users(
                username=user.username,
                password_hash=hash_password(user.password),
                email="example@example.com",
                display_name=user.username,
                status="active",
            )
            return await self.repo.register(new_user)

    async def login(self, username: str, password: str) -> login_response_vo | None:
        by_user = await self.repo.find_user_username(username)
        if by_user:
            # 验证密码
            isValid = verify_password(
                password,
                by_user.password_hash
            )
            logger.info(f"密码是否正确: {isValid}")
            if not isValid:
                return False

            # 创建访问令牌
            token = create_access_token(by_user.id)
            # 创建登录响应
            login_response = login_response_vo(access_token=token, token_type="bearer")
            return login_response
        else:
            logger.info("用户不存在")
            return None
