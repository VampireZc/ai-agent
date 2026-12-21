from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langgraph.graph.state import CompiledStateGraph, logger
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from agents.tools import query_conditions_products
from src.core.config import settings
from src.core.logging import get_logger

logger = get_logger(__name__)

SYSTEM_PROMPT = """
你是“安心保”的智能保险顾问。
你需要使用专业、准确、容易理解的语言回答用户的保险问题。
当信息不足时，应先向用户追问，不要编造保险产品或保障内容。
"""


async def init_chat_agent(checkpointer: AsyncPostgresSaver)-> CompiledStateGraph:
    # 初始化模型
    model = init_chat_model(
        model=settings.llm.chat_model,
        model_provider="deepseek",
        api_key=settings.llm.api_key,
        temperature=0.9,
        extra_body={"thinking": {"type": "disabled"}}
    )
    # 初始化工具
    tools = [query_conditions_products]
    # 初始化智能体绑定工具
    agent = create_agent(
        model,
        tools,
        system_prompt= SYSTEM_PROMPT,
        checkpointer= checkpointer

    )
    logger.info("智能体初始化完成~")
    return agent
