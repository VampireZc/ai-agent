from contextlib import asynccontextmanager

from fastapi import FastAPI
from starlette.responses import JSONResponse
from src.agents.main_graph import init_graph
from src.core.exceptions import ApplicationError
from src.agents.init_angent import init_chat_agent
from src.core.config import settings # 获取配置信息
from src.core.logger import get_logger, configure_logging # 配置日志
import uvicorn

configure_logging(settings.logging.level) # 设置日志的级别
logger = get_logger(__name__)

# 生命周期管理
@asynccontextmanager
async def post_construct(app: FastAPI):
    logger.info("应用启动")
    from src.infra.database import check_database, close_session
    from src.infra.checkpointer import init_checkpoint_pool, close_checkpoint_pool
    from src.rag import close_rag
    try:
        # 初始化数据库连接
        await check_database()
        # 初始化检查点池
        checkpointer = await init_checkpoint_pool()
        # 初始智能体
        # app.state.agent = await init_chat_agent(checkpointer)
        app.state.agent = await init_graph(checkpointer)

        yield
    finally:
        await close_session()
        await close_checkpoint_pool()
        # 关闭RAG组件
        close_rag()
        logger.info("应用关闭")

app = FastAPI(
    title=settings.app.name,
    debug=settings.app.debug,
    lifespan=post_construct
)

from src.modules.product.router import router as product_router
from src.modules.chat.router import router as chat_router
from src.modules.chat_agent.router import router as chat_agent_router

app.include_router(product_router) # 获取产品列表路由
app.include_router(chat_router) # 获取会话列表路由
app.include_router(chat_agent_router) # 对话接口


@app.get('/healthy',summary="检查服务是否健康")
def healthy() -> dict[str, str]:
    return { "status":"ok" }

# 统一异常处理
@app.exception_handler(ApplicationError)
async def application_error_handler(request, exc: ApplicationError):
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.code, "message": exc.message},
    )

# 启动应用
if __name__ == "__main__":
    uvicorn.run(
        "src.main:app",
        host=settings.app.host,
        port=settings.app.port,
        reload=settings.app.reload
    )

