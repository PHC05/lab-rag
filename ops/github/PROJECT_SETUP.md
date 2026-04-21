# GitHub 初始化执行手册

## 1. 前置条件

- 你需要一个具备以下权限的 GitHub personal access token：
- `repo`（私有仓库、issues、labels、milestones）
- `project`（当使用 `-CreateProjectV2` 时）
- 目标仓库管理员权限（用于分支保护）

## 2. 本地执行

在仓库根目录执行：

```powershell
powershell -ExecutionPolicy Bypass -File .\ops\github\bootstrap.ps1 `
  -GitHubToken "<YOUR_TOKEN>" `
  -Owner "<YOUR_GITHUB_USER_OR_ORG>" `
  -Repo "lab-local-rag" `
  -IsOrgOwner `
  -CreateProjectV2
```

如果你的 git push 鉴权由其他方式处理：

```powershell
powershell -ExecutionPolicy Bypass -File .\ops\github\bootstrap.ps1 `
  -GitHubToken "<YOUR_TOKEN>" `
  -Owner "<YOUR_GITHUB_USER_OR_ORG>" `
  -Repo "lab-local-rag" `
  -SkipGitPush
```

## 3. 脚本会创建什么

- 私有仓库（`lab-local-rag`）
- 标签：`功能需求`、`缺陷`、`任务`、`方案讨论`
- 里程碑：
  - `M1 基础可用`
  - `M2 质量与权限`
  - `M3 上线与复盘`
- 来自 `seed-issues.json` 的 12 条首周 Issue
- `main` 与 `dev` 分支保护规则
- 可选的 GitHub Project V2（`MVP-Week1`）

## 4. 执行后手工检查

1. 确认 `main` 与 `dev` 已开启保护。
2. 确认 PR 至少需要 1 位评审且 CI 校验通过后才能合并。
3. 确认新建 Issue 页面已显示模板。
4. 将 `CODEOWNERS` 中占位账号替换为真实账号。
