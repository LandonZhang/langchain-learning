"""启动本地 Agent Protocol Server，等价于在本目录执行 `langgraph dev`。

`langgraph.json` 中的 graphs 配置与这里保持一致，安装 langgraph-cli 后也可以直接用 `langgraph dev` 启动。
"""

import os
import sys

from langgraph_api.cli import run_server

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    sys.path.insert(0, os.getcwd())
    run_server(
        host="127.0.0.1",
        port=int(os.environ.get("AGENT_SERVER_PORT", "2024")),
        graphs={
            "supervisor": "./supervisor.py:graph",
            "researcher": "./researcher.py:graph",
        },
        n_jobs_per_worker=10,  # 允许 Supervisor 和后台 Subagent 的 Run 同时执行
        open_browser=True,
        server_level="WARNING",
    )
