# Changelog

## 1.2.0

- 新增 `todo done <id>` 命令，标记任务完成
- 新增 `--file` 参数，可以指定数据文件位置
- 修复：任务标题包含中文时 JSON 被转义成 `\uXXXX`
- 重构：`TodoStore` 拆分出 `_load` 和 `_save`
- 测试：补充 `TodoStore` 单元测试
- 不兼容：默认数据文件从 `~/.todo.json` 改为 `~/.config/todo/todos.json`

## 1.1.0

- 新增 `todo list` 命令
