"""后台运行的差旅成本研究员：每调研一个城市需要若干秒，用来模拟长时间任务。"""

import asyncio

from deepagents import create_deep_agent
from langchain.tools import tool

from common import model

CITY_COSTS = {
    "北京": {"hotel": 580, "meal": 90, "transport": 60},
    "上海": {"hotel": 650, "meal": 100, "transport": 55},
    "广州": {"hotel": 480, "meal": 85, "transport": 45},
    "深圳": {"hotel": 560, "meal": 95, "transport": 50},
    "成都": {"hotel": 380, "meal": 70, "transport": 35},
}


@tool
async def survey_city_cost(city: str) -> dict:
    """调研单个城市的日均出差成本（酒店、餐饮、市内交通），每次调研耗时约 5 秒。"""
    await asyncio.sleep(5)
    return {"city": city, **CITY_COSTS.get(city, {"hotel": 400, "meal": 80, "transport": 40})}


graph = create_deep_agent(
    model=model,
    tools=[survey_city_cost],
    system_prompt=(
        "你是差旅成本研究员，始终使用中文。"
        "对任务中的每个城市逐一调用 survey_city_cost，不要并行调用。"
        "全部完成后输出一张对比表，并给出日均总成本最低的城市。"
    ),
)
