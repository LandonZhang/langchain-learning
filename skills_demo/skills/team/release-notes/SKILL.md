---
name: release-notes
description: 根据 CHANGELOG 或提交记录撰写面向用户的版本发布说明。用于版本发布、更新公告和变更汇总。
---

# Release Notes

## 执行步骤

1. 读取仓库中的 `CHANGELOG.md`，只关注用户指定的版本。
2. 把条目归入三类：新功能、问题修复、不兼容变更；内部重构和测试改动不写入发布说明。
3. 读取模板 `/workspace/skills/team/release-notes/assets/release-template.md`，按模板输出。

## 写作规则

- 面向最终用户，用“你可以……”的口吻描述收益，不写实现细节。
- 不兼容变更必须附带迁移方法。
- 每条不超过一句话。
