from collections.abc import AsyncGenerator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    create_async_engine, AsyncEngine, async_sessionmaker, AsyncSession,
)

from src.core.config import settings
from src.core.logging import get_logger
logger = get_logger(__name__)

# 1、判断数据库的URL是否为空
if not settings.db or not settings.db.url:
    raise RuntimeError("数据库的URL不能为空")

DATABASE_URL = settings.db.url

# 2、创建异步的数据库引擎
engine: AsyncEngine = create_async_engine(
    DATABASE_URL,
    echo=settings.db.echo,
    pool_size=settings.db.pool_size,
    max_overflow=settings.db.max_overflow,
    pool_recycle=settings.db.pool_recycle,
    pool_pre_ping=True
)

#3、创建session工厂
AsyncSessionFactory = async_sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False
)


#4、获取session 工具
async def get_session() -> AsyncGenerator[ AsyncSession,None ]:
    async with AsyncSessionFactory() as session:
        yield session


#5、释放数据库连接池
async def close_session() -> None:
    await engine.dispose()
    logger.info("数据库连接池已释放")


#6、数据库健康检查
async def check_database() -> None:
    async with engine.connect() as connection:
        await connection.execute(text("SELECT 1"))
    logger.info("数据库健康检查成功")
