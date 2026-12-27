from langchain_core.messages import AIMessage, BaseMessage
from langgraph.constants import START, END
from langgraph.graph import StateGraph
from langgraph.types import Command
from src.core.logger import get_logger
from .intent_router import router
from .chitchat import init_chitchat_agent
from .init_angent import init_chat_agent

from .schemas import InsuranceAgentState, Intent

logger = get_logger(__name__)


# 1.路由节点
async def route_node(state: InsuranceAgentState)-> Command[Intent]:
   """意图识别节点"""

   previous_workflow = state.get("active_workflow", "")

   # 用户问题
   query = state["messages"][-1].text
   # 上下文
   previous_ai_message = find_previous_ai_message(state["messages"])
   context = f"上轮对话工作流:{previous_workflow}\n上轮对话AI回复:{previous_ai_message}"
   # 本轮意图识别
   intent_res = await router.route(
       query,
       context
   )

   if isinstance(intent_res, str):
       return Command(
           update={
               "messages": [AIMessage(content=intent_res)],
               "previous_workflow": previous_workflow,
               "active_workflow": "chitchat"
           },
           goto=END

       )

   # 更新state并指定下一个节点
   return Command(
       update={
           "previous_workflow": previous_workflow,
           "active_workflow": intent_res.intent
       },
       goto=intent_res.intent
   )


# 2.闲聊节点
# async def chitchat_node(state: InsuranceAgentState):
#     return { "messages": [AIMessage(content="你好，今天想聊点什么？")] }

# 3.保险推荐节点
async def recommendation_node(state: InsuranceAgentState) -> dict:
    return {"messages": [AIMessage("保险推荐工作流暂未接入。")]}


# 4.理赔节点
async def claim_node(state: InsuranceAgentState) -> dict:
    return {"messages": [AIMessage("理赔工作流暂未接入。")]}


# 5.人工节点
def human_handoff_node(state: InsuranceAgentState) -> dict:
    return {"messages": [AIMessage("已记录转人工请求，后续可接入人工客服系统。")]}


# 6.fallback节点
def feedback_node(state: InsuranceAgentState) -> dict:
    return {"messages": [AIMessage("我还不能确定你的需求，请说明是想咨询保险、推荐方案还是办理理赔。")]}


async def init_graph(checkpointer):
    builder = StateGraph(InsuranceAgentState)
    builder.add_node("route", route_node)
    # 添加闲聊子节点
    builder.add_node("chitchat", init_chitchat_agent())
    builder.add_node("recommendation_plan", await init_chat_agent())
    builder.add_node("claim", claim_node)
    builder.add_node("human_handoff", human_handoff_node)
    builder.add_node("feedback", feedback_node)

    builder.add_edge(START, "route")
    builder.add_edge("chitchat", END)
    builder.add_edge("recommendation_plan", END)
    builder.add_edge("claim", END)
    builder.add_edge("human_handoff", END)
    builder.add_edge("feedback", END)
    logger.info("Graph 初始化完成~")
    return builder.compile(checkpointer=checkpointer)



def find_previous_ai_message(messages: list[BaseMessage]) -> str:
    """查找本轮用户消息之前最近一条可展示的AI回复"""

    for message in reversed(messages[:-1]):
        # 跳过非AIMessage
        if not isinstance(message, AIMessage):
            continue
        # 跳过工具消息
        if message.tool_calls:
            continue
        # 如果是正常AIMessage，直接返回
        if message.text:
            return message.text
    # 如果是空消息
    return ""