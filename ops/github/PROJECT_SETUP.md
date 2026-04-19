# GitHub Bootstrap Runbook

## 1. Prerequisites

- A GitHub personal access token with permissions:
- `repo` (private repo, issues, labels, milestones)
- `project` (if using `-CreateProjectV2`)
- Admin rights on target repo (for branch protection)

## 2. Local Execution

Run from repository root:

```powershell
powershell -ExecutionPolicy Bypass -File .\ops\github\bootstrap.ps1 `
  -GitHubToken "<YOUR_TOKEN>" `
  -Owner "<YOUR_GITHUB_USER_OR_ORG>" `
  -Repo "lab-local-rag" `
  -IsOrgOwner `
  -CreateProjectV2
```

If your git push auth is handled separately:

```powershell
powershell -ExecutionPolicy Bypass -File .\ops\github\bootstrap.ps1 `
  -GitHubToken "<YOUR_TOKEN>" `
  -Owner "<YOUR_GITHUB_USER_OR_ORG>" `
  -Repo "lab-local-rag" `
  -SkipGitPush
```

## 3. What This Script Creates

- Private repository (`lab-local-rag`)
- Labels: `feature`, `bug`, `task`, `question`
- Milestones:
  - `M1 Basic Usability`
  - `M2 Quality and Permissions`
  - `M3 Rollout and Review`
- 12 week-1 seed issues from `seed-issues.json`
- Branch protection for `main` and `dev`
- Optional GitHub Project V2 (`MVP-Week1`)

## 4. Manual Checks After Run

1. Confirm `main` and `dev` branches are protected.
2. Confirm PR requires at least 1 reviewer and CI checks.
3. Confirm issue templates appear in "New issue".
4. Replace placeholder entries in `CODEOWNERS`.
