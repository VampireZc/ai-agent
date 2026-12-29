from collections.abc import Callable
from typing import TypeVar

from fastapi import Depends

from src.infra.database import AsyncSession, get_session

T = TypeVar("T")


def get_service(service_cls: type[T]) -> Callable[..., T]:
    """通用 Service 依赖工厂"""

    async def _get_service(
        session: AsyncSession = Depends(get_session),
    ) -> T:
        return service_cls(session)

    return _get_service
