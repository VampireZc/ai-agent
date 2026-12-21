from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool

from src.core.logging import get_logger
from src.core.config import settings

logger = get_logger(__name__)

# 定义数据库连接参数池
checkpoint_pool = AsyncConnectionPool(
    conninfo=settings.db.checkpoint_url,
    min_size=1, # 最小连接数
    max_size=10, # 最大连接数
    kwargs={
        "autocommit": True,  # 自动提交事务
        "prepare_threshold": 0,  # 不做预准备sql
        "row_factory": dict_row,  # 查询结果以dict返回
    },
    open=False,  # 不自动创建连接
)

# 初始化检查点池
async def init_checkpoint_pool() -> AsyncPostgresSaver:
    # 初始化连接
    await checkpoint_pool.open()
    # 等待连接池就绪
    await checkpoint_pool.wait()
    # 初始化checkpoint
    checkpoint = AsyncPostgresSaver(checkpoint_pool)
    await checkpoint.setup()
    logger.info("Checkpointer初始化成功~✅️")
    return checkpoint


# 移除检查点池
async def close_checkpoint_pool():
    """关闭检查点池"""
    await checkpoint_pool.close()
    logger.info("Checkpointer关闭成功~✅️")
