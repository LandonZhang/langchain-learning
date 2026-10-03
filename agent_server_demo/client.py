"""第 23 节：用 langgraph_sdk 调用本地 Agent Server。

先在本目录执行 `langgraph dev --port 2025`，再运行本脚本。
"""

import time

import httpx
from langgraph_sdk import get_sync_client

client = get_sync_client(url="http://127.0.0.1:2025")


def last_text(values: dict) -> str:
    """取出最后一条消息的文本。"""
    return values["messages"][-1]["content"]


print("===== 1. Assistants =====")
for a in client.assistants.search(graph_id="weather_agent"):
    print(a["graph_id"], a["name"], "version =", a["version"])

print("\n===== 2. Thread + runs.wait =====")
thread = client.threads.create()
result = client.runs.wait(
    thread["thread_id"],
    "weather_agent",  # 直接写 graph 名，等价于它的默认 Assistant
    input={"messages": [{"role": "user", "content": "北京天气怎么样？"}]},
)
print("回复：", last_text(result))

print("\n===== 3. 同一 Thread 第二轮 + 状态 =====")
result = client.runs.wait(
    thread["thread_id"],
    "weather_agent",
    input={"messages": [{"role": "user", "content": "那上海呢？"}]},
)
print("回复：", last_text(result))
state = client.threads.get_state(thread["thread_id"])
print("消息数：", len(state["values"]["messages"]), "| next：", state["next"])
print("checkpoint 数：", len(client.threads.get_history(thread["thread_id"], limit=100)))
print("Run 状态：", [r["status"] for r in client.runs.list(thread["thread_id"])])

print("\n===== 4. runs.stream =====")
for chunk in client.runs.stream(
    None,  # 无状态 Run：不绑定 Thread，跑完即丢弃
    "weather_agent",
    input={"messages": [{"role": "user", "content": "广州天气？"}]},
    stream_mode="updates",
):
    print(chunk.event, list(chunk.data.keys()) if chunk.event == "updates" else "")

print("\n===== 5. 后台 Run =====")
bg = client.threads.create()
run = client.runs.create(bg["thread_id"], "weather_agent", input={"messages": [{"role": "user", "content": "北京天气？"}]})
print("立即返回：", run["status"])
time.sleep(1)
print("1 秒后：", client.runs.get(bg["thread_id"], run["run_id"])["status"])
final = client.runs.join(bg["thread_id"], run["run_id"])
print("join 后：", client.runs.get(bg["thread_id"], run["run_id"])["status"], "|", last_text(final))

print("\n===== 6. 同一 Thread 并发：reject =====")
t = client.threads.create()
first = client.runs.create(t["thread_id"], "weather_agent", input={"messages": [{"role": "user", "content": "北京天气？"}]})
try:
    client.runs.create(
        t["thread_id"],
        "weather_agent",
        input={"messages": [{"role": "user", "content": "上海天气？"}]},
        multitask_strategy="reject",
    )
except httpx.HTTPStatusError as e:
    print("第二个 Run 被拒绝：", e.response.status_code)
client.runs.join(t["thread_id"], first["run_id"])

print("\n===== 7. 同一 Thread 并发：enqueue =====")
t = client.threads.create()
r1 = client.runs.create(t["thread_id"], "weather_agent", input={"messages": [{"role": "user", "content": "北京天气？"}]})
r2 = client.runs.create(
    t["thread_id"],
    "weather_agent",
    input={"messages": [{"role": "user", "content": "上海天气？"}]},
    multitask_strategy="enqueue",
)
time.sleep(1)
print("r1：", client.runs.get(t["thread_id"], r1["run_id"])["status"], "| r2：", client.runs.get(t["thread_id"], r2["run_id"])["status"])
client.runs.join(t["thread_id"], r2["run_id"])
print("最终消息类型：", [m["type"] for m in client.threads.get_state(t["thread_id"])["values"]["messages"]])
