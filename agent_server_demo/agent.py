"""第 23 节示例：注册到 Agent Server 的天气 Agent。"""

import time

from deepagents.middleware.patch_tool_calls import PatchToolCallsMiddleware
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.tools import tool

model = init_chat_model(
    "deepseek:deepseek-flash",
    temperature=0,
    max_tokens=2000,
    timeout=120,
    max_retries=2,
    extra_body={"thinking": {"type": "disabled"}},
)

WEATHER = {"北京": "晴，18°C", "上海": "小雨，21°C", "广州": "多云，27°C"}


@tool
def get_weather(city: str) -> str:
    """查询城市天气。"""
    time.sleep(3)  # 模拟慢接口，便于观察后台 Run 与并发策略
    return WEATHER.get(city, "暂无该城市数据")


SYSTEM_PROMPT = "你是天气助手，始终使用中文，回答不超过两句话。"

# 导出编译好的图，不要自己传 checkpointer：Server 会自动注入持久化
graph = create_agent(model, tools=[get_weather], system_prompt=SYSTEM_PROMPT)

# 同一个 Agent 加上 PatchToolCallsMiddleware：每次 Run 开始前，为没有结果的工具调用补一条错误 ToolMessage
patched_graph = create_agent(
    model,
    tools=[get_weather],
    system_prompt=SYSTEM_PROMPT,
    middleware=[PatchToolCallsMiddleware()],
)
