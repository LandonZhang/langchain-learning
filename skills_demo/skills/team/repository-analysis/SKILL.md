---
name: repository-analysis
description: 分析代码仓库的技术栈、入口、模块关系和测试情况，并生成结构化报告。用于代码仓库调研、接手评估和架构梳理。
license: MIT
allowed-tools: ls read_file glob grep execute write_file
metadata:
  owner: learning-team
  version: "2"
---

# Repository Analysis

## 输入要求

- 仓库必须已经存在于当前文件系统。
- 如果用户未指定目标目录，先确认目录，不要猜测。

## 执行步骤

1. 运行识别脚本，获得项目概况（语言、配置文件、入口、测试目录）：
   `python3 /workspace/skills/team/repository-analysis/scripts/detect_project.py <仓库目录>`
2. 根据脚本输出，阅读主要配置文件和入口文件，确认框架、依赖和构建方式。
3. 阅读核心模块，梳理模块关系和数据流。
4. 查看测试目录，确认测试覆盖的重点。
5. 读取报告模板 `/workspace/skills/team/repository-analysis/references/report-template.md`，严格按模板结构写报告。

## 证据要求

- 重要结论必须引用文件路径。
- 不确定的结论标记为“待验证”。
- 不要仅根据文件名推断实现，必须读过代码再下结论。
