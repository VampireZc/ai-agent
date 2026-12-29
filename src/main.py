import time
from contextlib import asynccontextmanager
from uuid import uuid4

import structlog.contextvars
from fastapi import FastAPI
from starlette.responses import JSONResponse
from src.agents.main_graph import init_graph
from src.core.exceptions import ApplicationError
from src.core.config import settings # 获取配置信息
from src.core.logger import get_logger, configure_logging # 配置日志
from fastapi import Request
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
from src.modules.auth.router import router as auth_router

app.include_router(product_router) # 获取产品列表路由
app.include_router(chat_router) # 获取会话列表路由
app.include_router(chat_agent_router) # 对话接口
app.include_router(auth_router) # 登录注册接口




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

# 日志中间件
@app.middleware("http")
async def logging_context_middleware(request: Request, call_next):
    logger.info(f"请求信息：{request.method} {request.url}")
    request_id = request.headers.get("X-Request-Id") or uuid4().hex[:8]
    structlog.contextvars.clear_contextvars() # 清空上下文变量
    structlog.contextvars.bind_contextvars( # 绑定上下文变量
        request_id=request_id,
        method=request.method,
        path=request.url.path
    )
    try:
        response = await call_next(request)
        response.headers["X-Request-Id"] = request_id
        logger.info(f"请求完成：{request.method} {request.url}")
    finally:
        structlog.contextvars.clear_contextvars() # 清空上下文变量

    return response

# 启动应用
if __name__ == "__main__":
    uvicorn.run(
        "src.main:app",
        host=settings.app.host,
        port=settings.app.port,
        reload=settings.app.reload
    )

