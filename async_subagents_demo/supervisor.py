"""Supervisor：把长时间调研委派给后台运行的 Async Subagent。"""

from deepagents import AsyncSubAgent, create_deep_agent

from common import model

graph = create_deep_agent(
    model=model,
    subagents=[
        AsyncSubAgent(
            name="travel-researcher",
            description="在后台调研多个城市的出差成本，输出对比表。适合耗时较长的多城市调研。",
            graph_id="researcher",  # 必须与 serve.py 中注册的 Graph 名称一致；不配置 url 时走进程内 ASGI
        ),
    ],
    system_prompt=("你是任务协调助手，始终使用中文。多城市成本调研属于长时间任务，必须委派给异步 Subagent travel-researcher。启动任务后立即把完整的 task_id 告诉用户，不要立即轮询。用户询问进度或结果时，再查询任务状态。"),
)
