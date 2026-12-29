from core.exceptions import ApplicationError
from pwdlib import PasswordHash
from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
import structlog
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash

from src.core.config import settings
from src.core.exceptions import ApplicationError

password_hash = PasswordHash.recommended()
bearer_scheme = HTTPBearer(auto_error=False)

class UnauthorizedError(ApplicationError):
    status_code = 401
    code = "UNAUTHORIZED"
    message = "未登录或令牌已经失效"

# 密码加密
def hash_password(plain:str)-> str:
    return password_hash.hash(plain)

# 密码验证
def verify_password(plain:str, hashed:str)-> bool:
    return password_hash.verify(plain , hashed)

# 创建访问令牌
def create_access_token(user_id: int)->str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(minutes=settings.jwt.expire_minutes),
    }

    return jwt.encode(
        payload, settings.jwt.secret_key, algorithm=settings.jwt.algorithm
    )

# 获取当前用户ID
def get_current_user_id(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> int:
    if not credentials:
        raise UnauthorizedError

    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.jwt.secret_key,
            algorithms=[settings.jwt.algorithm],
        )
        user_id = int(payload["sub"])

    except(jwt.PyJWKError,KeyError,ValueError):
        raise UnauthorizedError

    structlog.contextvars.bind_contextvars(user_id=user_id)
    return user_id
