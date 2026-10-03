# 仓库分析报告：todo-cli

## 1. 项目概况

- 目标：一个把待办事项保存在本地 JSON 文件中的命令行工具，支持添加、列出、标记完成三类操作（`README.md`）。
- 技术栈：纯 Python（`requires-python = ">=3.10"`），无第三方依赖（`dependencies = []`），使用标准库 `argparse`、`json`、`dataclasses`、`pathlib`；测试使用标准库 `unittest`（`pyproject.toml`）。
- 规模：共 7 个文件，其中 Python 文件 4 个（`src/todo/__init__.py`、`src/todo/cli.py`、`src/todo/store.py`、`tests/test_store.py`），语言占比 100% Python；另有 `pyproject.toml`、`README.md`、`CHANGELOG.md`。
- 版本：1.2.0（`pyproject.toml`、`CHANGELOG.md`）。
- 构建/分发方式：通过 `[project.scripts]` 注册控制台入口 `todo = "todo.cli:main"`（`pyproject.toml`），未声明构建后端（`build-system` 段缺失，属待验证项）。

## 2. 入口与模块关系

| 模块 | 职责 | 依赖 |
|-|-|-|
| `src/todo/cli.py` | 命令行入口：解析参数、分发 `add` / `list` / `done` 子命令、格式化输出 | `argparse`、`pathlib`、`todo.store`（`DEFAULT_PATH`、`TodoStore`） |
| `src/todo/store.py` | 数据层：定义 `Todo` 数据类与 `TodoStore` 读写类，负责 JSON 序列化与文件落盘 | `json`、`dataclasses`、`pathlib` |
| `src/todo/__init__.py` | 包导出，公开 `Todo`、`TodoStore` | `todo.store` |
| `tests/test_store.py` | `TodoStore` 单元测试 | `unittest`、`tempfile`、`todo.store` |

依赖方向为单向：`cli.py` → `store.py`，`store.py` 不反向依赖 CLI，分层清晰。`__init__.py` 仅做导出，无副作用逻辑。

## 3. 主流程

以 `todo add "写周报"` 为例（`src/todo/cli.py`）：

1. `main()` 用 `argparse` 构建解析器，注册全局 `--file`（默认 `DEFAULT_PATH`）与 `add` / `list` / `done` 三个子命令；子命令为必填（`required=True`）。
2. 解析后实例化 `TodoStore(args.file)`（`cli.py`）。
3. 进入 `add` 分支，调用 `store.add(args.title)`（`cli.py`）。
4. `TodoStore.add()` 先 `_load()` 读取现有数据，再以 `id=len(todos) + 1` 生成新任务，最后 `_save()` 写回（`store.py`）。
5. `_load()` 在文件不存在时返回空列表，否则读取 UTF-8 文本并 `json.loads`，逐条构造 `Todo(**item)`（`store.py`）。
6. `_save()` 先 `mkdir(parents=True, exist_ok=True)` 确保父目录存在，再以 `ensure_ascii=False, indent=2` 写回 JSON（`store.py`）。
7. 回到 CLI，打印 `已添加 #<id> <title>`（`cli.py`）。

`list` 分支遍历 `store.list()` 并按 `[x]` / `[ ]` 打印；`done` 分支调用 `store.done(args.id)`，在 `store.py` 中线性查找匹配 `id` 的任务，置 `done = True` 后保存并返回，未找到则抛出 `KeyError`。

## 4. 测试情况

- 测试文件：`tests/test_store.py`（唯一测试文件）。
- 覆盖重点：
  - `test_add_and_list`：验证新增后 `list()` 返回的标题正确。
  - `test_done`：验证 `done()` 返回对象的 `done` 为 `True`。
  - `test_chinese_title_not_escaped`：验证中文标题在落盘文件中不被转义为 `\uXXXX`，对应 1.2.0 的修复项。
  - 测试通过 `tempfile.mkdtemp()` 隔离数据文件，不污染用户真实配置目录。
- 缺口：
  - 未覆盖 `TodoStore.done()` 对不存在 id 抛出 `KeyError` 的路径（`store.py`）。
  - 未覆盖 `_load()` 在文件不存在时返回空列表的分支（`store.py`）。
  - 未覆盖 `_save()` 自动创建父目录的行为（`store.py`）。
  - 未覆盖 id 生成逻辑在删除/重复场景下的表现（当前无删除功能）。
  - `src/todo/cli.py` 完全没有测试，参数解析与输出格式均未被验证。
  - 未覆盖 JSON 文件损坏（非法 JSON）时的行为。

## 5. 风险与建议

| 类型 | 描述 | 依据 | 结论性质 |
|-|-|-|-|
| 可靠性 | id 由 `len(todos) + 1` 生成，若数据文件中存在 id 空洞或重复，会产生重复 id，导致 `done` 命中错误任务 | `src/todo/store.py` | 事实 |
| 可靠性 | `_load()` 直接 `json.loads`，文件内容损坏或结构不符时抛出未捕获异常，CLI 会以 traceback 崩溃 | `src/todo/store.py`、`src/todo/cli.py` | 事实 |
| 可靠性 | `done` 命令对不存在的 id 抛出 `KeyError`，CLI 未捕获，用户看到的是 Python 异常而非友好提示 | `src/todo/store.py`、`src/todo/cli.py` | 事实 |
| 可靠性 | 写入非原子（直接 `write_text` 覆盖），进程中断可能损坏数据文件 | `src/todo/store.py` | 事实 |
| 可维护性 | 无 `build-system` 段，`pip install` / 构建行为依赖工具默认推断 | `pyproject.toml` | 待验证 |
| 可维护性 | 无 lint / 格式化 / CI 配置，代码风格靠人工维持 | 仓库根目录文件列表 | 事实 |
| 可维护性 | CLI 层无测试，重构 `cli.py` 缺少回归保护 | `tests/test_store.py` | 事实 |
| 安全 | 数据文件路径来自 `--file` 参数且无校验，属本地工具常规用法，风险较低 | `src/todo/cli.py` | 待验证 |
| 兼容性 | 1.2.0 将默认数据文件从 `~/.todo.json` 改为 `~/.config/todo/todos.json`，老用户数据不会自动迁移 | `CHANGELOG.md`、`src/todo/store.py` | 事实 |

建议优先级：先为 `done` 的 `KeyError` 与 `_load()` 的解析失败增加友好错误处理，再将 id 生成改为基于现有最大 id 递增，最后补充 `cli.py` 的测试与原子写入。
