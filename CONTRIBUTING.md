# 贡献指南

## 分支策略

- `main`：受保护，仅保留可发布代码。
- `dev`：受保护，用于当前里程碑集成。
- `feature/*`：短生命周期功能分支。

## Pull Request 规则

- 默认将 PR 合并到 `dev`。
- 至少需要 1 位评审通过。
- PR 描述必须关联 Issue。
- 合并前 CI 必须全部通过。

## Commit 约定

使用“前缀 + 简短描述”的格式：

- `feat:` 新功能
- `fix:` 缺陷修复
- `docs:` 文档更新
- `chore:` 维护类改动

示例：

- `feat: add group-scoped upload endpoint`
- `fix: enforce citation fallback on low confidence`

## 完成定义（Definition of Done）

- 已实现 Issue 中约定的验收标准。
- 已补充测试或验证步骤。
- 行为变更已同步更新文档。
- 提交中不包含密钥或凭据。
