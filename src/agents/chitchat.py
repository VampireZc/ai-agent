from typing import NotRequired

from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessage, SystemMessage, HumanMessage
from langgraph.constants import START, END
from langgraph.graph import StateGraph

from src.core.logger import get_logger

from src.agents.schemas import InsuranceAgentState
from src.core.config import settings
logger = get_logger(__name__)


SYSTEM_MESSAGE = """
你是保险智能客服，负责处理与保险业务无关的普通聊天。

要求：
1. 回复友好、自然，最多两句话。
2. 不假装有个人经历、情感、实时信息或外部能力。
3. 不回答医疗、法律、投资等高风险专业建议。
4. 每次回复都自然引导用户回到保险产品、投保或理赔业务。
5. 超出能力范围时，如实说明无法提供。
""".strip()

MAX_CHAT_COUNT = 3

class ChitAgentState(InsuranceAgentState):
    """闲聊子Agent的状态"""
    chitchat_count: NotRequired[int]

class ChatAgent:
    def __init__(self)-> None:
        self.model = init_chat_model(
            model="qwen4-max",
            model_provider="openai",
            extra_body={"enable_thinking": False},
            api_key=settings.dash_scope.api_key,
            base_url=settings.dash_scope.api_base_url,
        )

    async def handle_chitchat(
        self,
        state: ChitAgentState
    ):
        chat_count = state.get("chitchat_count", 0)

        # 重置闲聊次数
        if state.get("previous_workflow") != "chitchat":
            chat_count = 0

        if chat_count >= MAX_CHAT_COUNT:
            logger.info("闲聊次数已经达到上限，无法继续与用户聊天")
            return {
                "messages": [AIMessage(content="我无法继续与您聊天。")]
            }

        # 调用模型
        response = await self.model.ainvoke([
            SystemMessage(content=SYSTEM_MESSAGE),
            *state["messages"]
        ])

        # 更新状态
        return {
            "messages": [response],
            "chitchat_count": chat_count + 1
        }

    def build(self):
        builder = StateGraph(ChitAgentState)
        builder.add_node("chitchat", self.handle_chitchat)
        # 设置入口和出口
        builder.set_entry_point("chitchat")
        builder.set_finish_point("chitchat")

        # 使用父Graph提供的Checkpointer，保存子图私有状态
        return builder.compile(checkpointer=True)




def init_chitchat_agent():
    return ChatAgent().build()