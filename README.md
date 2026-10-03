# LangChain、LangGraph 与 Deep Agents 学习记录

本仓库保存 LangChain、LangGraph、Deep Agents 的学习 Notebook、配套代码、示例项目和实验结果，供后续复习与查阅。

文字教程：[飞书学习文档](https://my.feishu.cn/wiki/D2ZhwIiGqijl1lktzRUcHi3Encc)。

## 如何回看

建议按下方索引阅读 Notebook，并结合文字教程理解代码和运行结果。Notebook 已保存单元格输出，回顾已有结果时无需重新调用模型或启动服务。部分实验包含错误或边界条件输出，可结合对应单元格说明阅读。

`sandbox_outputs/`、`deepagents_fs_demo/`、`deepagents_shell_demo/` 中的实验产物也保留在仓库中，包括分析报告、文件写入结果、数据汇总和二进制传输样例。

## 学习内容索引

### LangChain 基础与工具

| Notebook | 内容 |
| --- | --- |
| [01_models_messages.ipynb](01_models_messages.ipynb) | 模型调用与消息 |
| [02_tools.ipynb](02_tools.ipynb) | 工具定义与使用 |
| [03_structured_output.ipynb](03_structured_output.ipynb) | 结构化输出 |
| [04_agents.ipynb](04_agents.ipynb) | Agent（智能体）基础 |
| [05_short_term_memory.ipynb](05_short_term_memory.ipynb) | 短期记忆 |
| [05b_langsmith_observability.ipynb](05b_langsmith_observability.ipynb) | LangSmith 可观测性 |
| [06_runtime_context.ipynb](06_runtime_context.ipynb) | 运行时上下文 |
| [07_middleware.ipynb](07_middleware.ipynb) | Middleware（中间件） |
| [07b_deepagents_middleware_tests.ipynb](07b_deepagents_middleware_tests.ipynb) | Deep Agents 中间件安全用例 |
| [08_mcp.ipynb](08_mcp.ipynb) | MCP（模型上下文协议） |
| [09_mcp_stdio_agent.ipynb](09_mcp_stdio_agent.ipynb) | stdio MCP 服务与智能体 |

### Deep Agents

| Notebook | 内容 |
| --- | --- |
| [10_deepagents_quickstart.ipynb](10_deepagents_quickstart.ipynb) | 入门与基础定制 |
| [11_deepagents_backends_filesystem.ipynb](11_deepagents_backends_filesystem.ipynb) | 后端与文件系统 |
| [12_deepagents_sandbox_interpreter.ipynb](12_deepagents_sandbox_interpreter.ipynb) | 沙箱与解释器 |
| [13_deepagents_skills.ipynb](13_deepagents_skills.ipynb) | Skills（技能） |
| [14_deepagents_memory_retrieval_profile.ipynb](14_deepagents_memory_retrieval_profile.ipynb) | 记忆、检索与用户画像 |
| [15_deepagents_subagents.ipynb](15_deepagents_subagents.ipynb) | Subagents（子智能体）与任务委派 |

### LangGraph

| Notebook | 内容 |
| --- | --- |
| [18_langgraph_stategraph.ipynb](18_langgraph_stategraph.ipynb) | StateGraph 核心语法 |
| [19_langgraph_state_reducer.ipynb](19_langgraph_state_reducer.ipynb) | 状态、Reducer（状态合并函数）与消息状态 |
| [20_langgraph_routing_parallel_subgraph.ipynb](20_langgraph_routing_parallel_subgraph.ipynb) | 路由、并行与子图 |
| [21_langgraph_persistence_interrupt.ipynb](21_langgraph_persistence_interrupt.ipynb) | 持久化、中断与故障恢复 |
| [22_langgraph_streaming.ipynb](22_langgraph_streaming.ipynb) | Streaming（流式输出） |
| [23_langgraph_cli_agent_server.ipynb](23_langgraph_cli_agent_server.ipynb) | LangGraph CLI（命令行工具）与 Agent Server（智能体服务） |

### 补充实验与记录

| 文件 | 内容 |
| --- | --- |
| [mysql_state_checkpointer_demo.ipynb](mysql_state_checkpointer_demo.ipynb) | MySQL 状态持久化实验 |
| [sqlite_state_checkpointer_demo.ipynb](sqlite_state_checkpointer_demo.ipynb) | SQLite 状态持久化实验 |
| [temp.ipynb](temp.ipynb) | 环境变量检查和依赖版本快照 |
| [test.py](test.py) | MCP 工具列表的文本输出快照；虽然后缀为 `.py`，但不能作为 Python 脚本执行 |

## 配套目录与脚本

| 路径 | 用途 |
| --- | --- |
| `MCP_Server/` | MCP 服务端示例 |
| `agent_server_demo/` | 第 23 节的本地智能体服务与客户端 |
| `async_subagents_demo/` | 异步子智能体服务示例 |
| `agent_workspace/` | 文件系统实验使用的天气小工具示例项目 |
| `skills_demo/` | 自定义技能、模板、辅助脚本与待办事项示例项目 |
| `sandbox_outputs/` | 沙箱和技能实验生成的报告、数据及传输结果 |
| `deepagents_fs_demo/` | 文件系统后端写入结果 |
| `deepagents_shell_demo/` | Shell 工具执行结果 |
| `assets/` | 教学图片等资源 |
| `.agents/skills/` | 本次学习使用的第三方技能文件，随仓库保存 |
| `skills-lock.json` | 第三方技能的来源、路径和内容哈希记录；不是 Python 依赖锁文件 |
| `docker_sandbox.py` | 第 12、13 节复用的本地 Docker 沙箱后端 |
| `handbook_search.py` | 第 14、15 节复用的模拟员工手册检索器 |

## 重新运行实验

1. 从仓库根目录打开 Notebook，选择安装了对应依赖的 Python 内核。
2. 按 Notebook 中的说明准备依赖；主要涉及 `langchain`、`langgraph`、`deepagents`、模型适配包、MCP 工具及相应服务组件。当前仓库没有统一的 Python 依赖锁文件。
3. 模型实验主要使用 DeepSeek。运行前设置 `DEEPSEEK_API_KEY`；涉及 LangSmith 的实验还需设置 `LANGSMITH_API_KEY`。MySQL 实验另需数据库连接配置，具体字段见对应 Notebook。
4. Docker 沙箱实验需要本机 Docker；部分沙箱实验涉及额外服务或独立环境。第 12 节记录了不同 MCP 依赖版本之间的冲突，应按该节说明准备环境。
5. 服务实验按对应 Notebook 和脚本说明启动。`agent_server_demo/` 使用端口 `2025`；`async_subagents_demo/` 默认使用端口 `2024`，可通过 `AGENT_SERVER_PORT` 调整。

`temp.ipynb` 中保存的版本快照为：`deepagents 0.7.19`、`langchain-quickjs 0.3.7`、`langgraph-api 0.15.1`、`langgraph-sdk 0.4.5`。这是该次运行的记录，不代表全部依赖或兼容性保证。

重新运行可能覆盖实验产物，并产生模型调用费用。只回看已有结果时，直接阅读已保存的输出即可。

## 文件保留规则

仓库保留 Notebook 输出、配套示例和实验产物。`.gitignore` 排除 Python 环境与缓存、SQLite 数据库、LangGraph 服务缓存、服务运行日志、临时操作文件、系统杂项，以及本地凭据文件。

`agent_workspace/.env` 和 `agent_workspace/config/credentials.json` 是文件系统安全演示中的占位凭据文件，本次不提交；对应 Notebook 保留了创建这些文件的演示代码。真实凭据应保存在本机环境变量或被忽略的配置文件中。

`.agents/` 与 `skills-lock.json` 一并提交。`.claude/` 是指向技能目录的本地工具链接，不提交。第三方技能目录保留原文。
