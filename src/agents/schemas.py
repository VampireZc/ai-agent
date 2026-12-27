from typing import Literal

from langgraph.graph import MessagesState
from pydantic import BaseModel,Field

Intent = Literal[
    "chitchat", # 闲聊
    "recommendation_plan", # 推荐计划
    "claim", # 投诉
    "human_handoff", # 人工转接
    "feedback", # 反馈
]


class RouterResult(BaseModel):
    """意图识别"""

    intent: Intent = Field(description="本轮消息应该进入工作流")
    reason: str = Field(description="识别意图的原因")

class InsuranceAgentState(MessagesState):
    """保险顾问主要的Graph状态"""

    previous_workflow : Intent
    active_workflow: Intent