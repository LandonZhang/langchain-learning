"""FastMCP 正式传输学习服务器。

同一个 `mcp` 实例既可以通过 stdio 暴露，也可以通过 Streamable HTTP 暴露；
组件定义完全不变，变化的只有传输方式。

以下命令均在项目根目录、已执行 `conda activate bytedance` 后运行。

直接启动：

    python transport_demo/server.py                    # stdio，等待 Host 通过管道连接
    python transport_demo/server.py --transport http   # http://127.0.0.1:8000/mcp

通过 FastMCP CLI 启动（CLI 只导入模块级的 `mcp`，会忽略 `__main__` 代码块）：

    fastmcp run transport_demo/server.py
    fastmcp run transport_demo/server.py --transport http --port 8000

不写客户端代码，直接用 CLI 检查和调用（CLI 会以 stdio 自动拉起服务器）：

    fastmcp inspect transport_demo/server.py
    fastmcp list transport_demo/server.py --resources --prompts --input-schema --output-schema
    fastmcp call transport_demo/server.py add a=3 b=4
    fastmcp call transport_demo/server.py create_order --input-json '{"request": {"product": "Notebook", "quantity": 2}}'
    fastmcp call transport_demo/server.py config://app
    fastmcp call transport_demo/server.py users://42/profile
    fastmcp call transport_demo/server.py summarize --prompt text="FastMCP 很好用" style=要点式

连接已启动的 HTTP 服务器（本服务器未启用鉴权，`--auth none` 可跳过 CLI 默认的 OAuth 探测）：

    fastmcp list http://127.0.0.1:8000/mcp --auth none
    fastmcp call http://127.0.0.1:8000/mcp runtime_info --auth none

浏览器可视化调试（需要 Node.js；首次运行会通过 npx 下载 MCP Inspector）：

    fastmcp dev inspector transport_demo/server.py
"""

import argparse
import asyncio
import logging
import sys
from time import perf_counter
from typing import Annotated, Literal

from fastmcp import FastMCP
from fastmcp.dependencies import CurrentContext
from fastmcp.prompts import Message
from fastmcp.server.context import Context
from fastmcp.server.middleware import Middleware, MiddlewareContext
from mcp.types import ToolAnnotations
from pydantic import BaseModel, Field

# stdio 模式下 stdout 专用于 MCP 协议消息，任何写入 stdout 的内容都会破坏通信，
# 因此服务端日志必须写入 stderr，并且服务端代码中不能使用 print()。
logging.basicConfig(
    level=logging.INFO,
    stream=sys.stderr,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("transport_demo.server")


class CalcResult(BaseModel):
    expression: str = Field(description="计算表达式")
    result: int = Field(description="计算结果")


class OrderRequest(BaseModel):
    product: str = Field(min_length=1, description="商品名称")
    quantity: int = Field(gt=0, le=10, description="购买数量，范围 1～10")


class OrderSummary(BaseModel):
    product: str = Field(description="商品名称")
    quantity: int = Field(description="购买数量")
    total_price: float = Field(description="总价，单价固定为 12.5")


class RuntimeInfo(BaseModel):
    server_name: str = Field(description="服务器名称")
    transport: Literal["stdio", "sse", "streamable-http"] | None = Field(
        description="当前服务器使用的传输方式"
    )
    request_id: str = Field(description="当前 MCP 请求 ID")


class TaskReport(BaseModel):
    steps: int = Field(description="已完成的步骤数")
    status: Literal["completed"] = Field(description="任务状态")


class AuditMiddleware(Middleware):
    """记录每个 MCP 请求的方法名与耗时。"""

    async def on_request(self, context: MiddlewareContext, call_next):
        started_at = perf_counter()
        try:
            return await call_next(context)
        finally:
            elapsed_ms = (perf_counter() - started_at) * 1000
            logger.info("请求 %s 完成，耗时 %.1fms", context.method, elapsed_ms)


mcp = FastMCP(
    "传输层学习服务器",
    instructions="用于学习 FastMCP stdio 与 HTTP 传输的演示服务器。",
)
mcp.add_middleware(AuditMiddleware())


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=False))
def add(a: int, b: int) -> CalcResult:
    """计算两个整数之和。"""
    return CalcResult(expression=f"{a} + {b}", result=a + b)


@mcp.tool
def create_order(request: OrderRequest) -> OrderSummary:
    """按照固定单价 12.5 创建演示订单。"""
    return OrderSummary(
        product=request.product,
        quantity=request.quantity,
        total_price=request.quantity * 12.5,
    )


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=False))
def runtime_info(ctx: Context = CurrentContext()) -> RuntimeInfo:
    """返回当前请求所使用的传输方式与请求 ID。"""
    return RuntimeInfo(
        server_name=ctx.fastmcp.name,
        transport=ctx.transport,
        request_id=ctx.request_id,
    )


@mcp.tool
async def long_task(
    steps: Annotated[int, Field(ge=1, le=5, description="执行步数")] = 3,
    ctx: Context = CurrentContext(),
) -> TaskReport:
    """模拟耗时任务，并通过 MCP 通知向客户端发送日志与进度。"""
    for step in range(1, steps + 1):
        await asyncio.sleep(1)
        await ctx.info(f"完成第 {step} 步")
        await ctx.report_progress(progress=step, total=steps, message=f"第 {step} 步")
    logger.info("long_task 执行完成，共 %d 步", steps)
    return TaskReport(steps=steps, status="completed")


@mcp.resource(
    "config://app",
    name="应用配置",
    description="返回演示应用的静态配置",
    mime_type="application/json",
)
def app_config() -> dict:
    return {"theme": "dark", "language": "zh-CN", "version": 1}


@mcp.resource(
    "users://{user_id}/profile",
    name="用户资料",
    description="根据 URI 中的 user_id 动态生成用户资料",
    mime_type="application/json",
)
def user_profile(user_id: str) -> dict:
    return {"user_id": user_id, "display_name": f"用户-{user_id}"}


@mcp.prompt
def summarize(text: str, style: str = "简洁") -> list[Message]:
    """生成摘要任务提示词。"""
    return [
        Message("你是一名擅长提炼要点的中文写作助手。"),
        Message(f"请以{style}风格总结以下内容：\n\n{text}"),
    ]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="FastMCP 传输层学习服务器")
    parser.add_argument(
        "--transport",
        choices=["stdio", "http"],
        default="stdio",
        help="传输方式，默认 stdio",
    )
    parser.add_argument("--host", default="127.0.0.1", help="HTTP 监听地址")
    parser.add_argument("--port", type=int, default=8000, help="HTTP 监听端口")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    if args.transport == "http":
        mcp.run(transport="http", host=args.host, port=args.port)
    else:
        mcp.run(transport="stdio", show_banner=False)
