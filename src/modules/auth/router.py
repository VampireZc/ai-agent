from fastapi import APIRouter
from fastapi.params import Depends
from src.infra.database import AsyncSession, get_session

from .schemas import register_frontend_dto
from .service import AuthService

router = APIRouter(prefix="/api/v1/auth", tags=["登录注册"])

@router.post("/register")
async def register(
    request: register_frontend_dto,
    session: AsyncSession = Depends(get_session),
):
    service = AuthService(session)
    return await service.register(request)

@router.post("/login")
async def login(
    username: str,
    password: str,
    session: AsyncSession = Depends(get_session),
):
    service = AuthService(session)
    return await service.login(username, password)
