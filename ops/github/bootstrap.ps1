param(
    [Parameter(Mandatory = $true)]
    [string]$GitHubToken,

    [Parameter(Mandatory = $true)]
    [string]$Owner,

    [string]$Repo = "lab-local-rag",

    [switch]$IsOrgOwner,

    [switch]$CreateProjectV2,

    [switch]$SkipGitPush
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Write-Step([string]$Message) {
    Write-Host "==> $Message" -ForegroundColor Cyan
}

function Invoke-GitHubRest {
    param(
        [Parameter(Mandatory = $true)][string]$Method,
        [Parameter(Mandatory = $true)][string]$Path,
        [object]$Body = $null
    )

    $headers = @{
        Authorization          = "Bearer $GitHubToken"
        Accept                 = "application/vnd.github+json"
        "X-GitHub-Api-Version" = "2022-11-28"
        "User-Agent"          = "lab-local-rag-bootstrap"
    }

    $uri = "https://api.github.com$Path"
    if ($null -eq $Body) {
        return Invoke-RestMethod -Method $Method -Uri $uri -Headers $headers
    }

    $json = $Body | ConvertTo-Json -Depth 20
    return Invoke-RestMethod -Method $Method -Uri $uri -Headers $headers -Body $json -ContentType "application/json"
}

function Invoke-GitHubGraphQL {
    param(
        [Parameter(Mandatory = $true)][string]$Query,
        [hashtable]$Variables = @{}
    )

    $headers = @{
        Authorization = "Bearer $GitHubToken"
        Accept        = "application/vnd.github+json"
        "User-Agent"  = "lab-local-rag-bootstrap"
    }

    $payload = @{
        query     = $Query
        variables = $Variables
    } | ConvertTo-Json -Depth 20

    $resp = Invoke-RestMethod -Method POST -Uri "https://api.github.com/graphql" -Headers $headers -Body $payload -ContentType "application/json"
    if ($resp.errors) {
        throw ($resp.errors | ConvertTo-Json -Depth 10)
    }
    return $resp.data
}

function Ensure-Repo {
    Write-Step "检查仓库 $Owner/$Repo"
    $exists = $true
    try {
        [void](Invoke-GitHubRest -Method GET -Path "/repos/$Owner/$Repo")
    } catch {
        $exists = $false
    }

    if ($exists) {
        Write-Host "仓库已存在。"
        return
    }

    Write-Step "创建私有仓库 $Owner/$Repo"
    $body = @{
        name         = $Repo
        private      = $true
        has_issues   = $true
        has_projects = $true
        auto_init    = $false
        description  = "实验室离线 RAG 门户项目。"
    }

    if ($IsOrgOwner) {
        [void](Invoke-GitHubRest -Method POST -Path "/orgs/$Owner/repos" -Body $body)
    } else {
        [void](Invoke-GitHubRest -Method POST -Path "/user/repos" -Body $body)
    }
}

function Ensure-LocalGitAndPush {
    if ($SkipGitPush) {
        Write-Host "已启用 SkipGitPush，跳过本地 git push。"
        return
    }

    Write-Step "检查本地 Git 状态并推送分支"
    $safeRepoPath = (Get-Location).Path.Replace("\", "/")

    $insideRepo = $false
    try {
        $check = git -c "safe.directory=$safeRepoPath" rev-parse --is-inside-work-tree 2>$null
        if ($check -eq "true") { $insideRepo = $true }
    } catch {
        $insideRepo = $false
    }

    if (-not $insideRepo) {
        git init -b main | Out-Null
    }

    $headExists = $true
    try {
        git -c "safe.directory=$safeRepoPath" rev-parse --verify HEAD | Out-Null
    } catch {
        $headExists = $false
    }

    if (-not $headExists) {
        git -c "safe.directory=$safeRepoPath" add .
        git -c "safe.directory=$safeRepoPath" commit -m "chore: bootstrap repository skeleton"
    }

    $originUrl = "https://github.com/$Owner/$Repo.git"
    $hasOrigin = $true
    try {
        git -c "safe.directory=$safeRepoPath" remote get-url origin | Out-Null
    } catch {
        $hasOrigin = $false
    }

    if (-not $hasOrigin) {
        git -c "safe.directory=$safeRepoPath" remote add origin $originUrl
    } else {
        git -c "safe.directory=$safeRepoPath" remote set-url origin $originUrl
    }

    git -c "safe.directory=$safeRepoPath" branch -M main
    git -c "safe.directory=$safeRepoPath" push -u origin main

    $devExists = $true
    try {
        git -c "safe.directory=$safeRepoPath" show-ref --verify refs/heads/dev | Out-Null
    } catch {
        $devExists = $false
    }

    if (-not $devExists) {
        git -c "safe.directory=$safeRepoPath" checkout -b dev
    } else {
        git -c "safe.directory=$safeRepoPath" checkout dev
    }
    git -c "safe.directory=$safeRepoPath" push -u origin dev
    git -c "safe.directory=$safeRepoPath" checkout main
}

function Ensure-Labels {
    Write-Step "创建标签（labels）"
    $labels = @(
        @{ name = "功能需求"; color = "0E8A16"; description = "新功能或能力建设" },
        @{ name = "缺陷"; color = "D73A4A"; description = "缺陷或回归问题" },
        @{ name = "任务"; color = "1D76DB"; description = "执行任务" },
        @{ name = "方案讨论"; color = "5319E7"; description = "方案或产品讨论" }
    )

    foreach ($label in $labels) {
        try {
            [void](Invoke-GitHubRest -Method POST -Path "/repos/$Owner/$Repo/labels" -Body $label)
        } catch {
            Write-Host "标签 $($label.name) 已存在或创建失败。"
        }
    }
}

function Ensure-Milestones {
    Write-Step "创建里程碑（milestones）"
    $ms = @(
        "M1 基础可用",
        "M2 质量与权限",
        "M3 上线与复盘"
    )

    $existing = Invoke-GitHubRest -Method GET -Path "/repos/$Owner/$Repo/milestones?state=all&per_page=100"
    foreach ($title in $ms) {
        if ($existing.title -contains $title) {
            continue
        }
        [void](Invoke-GitHubRest -Method POST -Path "/repos/$Owner/$Repo/milestones" -Body @{ title = $title })
    }
}

function Get-MilestoneNumberMap {
    $existing = Invoke-GitHubRest -Method GET -Path "/repos/$Owner/$Repo/milestones?state=all&per_page=100"
    $map = @{}
    foreach ($m in $existing) {
        $map[$m.title] = $m.number
    }
    return $map
}

function Seed-Issues {
    Write-Step "初始化首周 Issue"
    $seedPath = Join-Path $PSScriptRoot "seed-issues.json"
    if (-not (Test-Path $seedPath)) {
        throw "seed-issues.json 未找到：$seedPath"
    }

    $issues = Get-Content -Raw $seedPath | ConvertFrom-Json
    $existing = Invoke-GitHubRest -Method GET -Path "/repos/$Owner/$Repo/issues?state=all&per_page=100"
    $existingTitles = @($existing.title)
    $msMap = Get-MilestoneNumberMap

    foreach ($issue in $issues) {
        if ($existingTitles -contains $issue.title) {
            continue
        }

        $payload = @{
            title  = $issue.title
            body   = $issue.body
            labels = @($issue.labels)
        }

        if ($issue.milestone -and $msMap.ContainsKey($issue.milestone)) {
            $payload.milestone = $msMap[$issue.milestone]
        }

        [void](Invoke-GitHubRest -Method POST -Path "/repos/$Owner/$Repo/issues" -Body $payload)
    }
}

function Ensure-BranchProtection {
    Write-Step "应用 main/dev 分支保护规则"
    $protectionBody = @{
        required_status_checks = @{
            strict   = $true
            contexts = @("lint", "unit-tests", "security-basic")
        }
        enforce_admins = $true
        required_pull_request_reviews = @{
            required_approving_review_count = 1
            dismiss_stale_reviews           = $true
            require_code_owner_reviews      = $false
        }
        restrictions                     = $null
        required_linear_history          = $false
        allow_force_pushes               = $false
        allow_deletions                  = $false
        block_creations                  = $false
        required_conversation_resolution = $true
        lock_branch                      = $false
        allow_fork_syncing               = $true
    }

    foreach ($branch in @("main", "dev")) {
        try {
            [void](Invoke-GitHubRest -Method PUT -Path "/repos/$Owner/$Repo/branches/$branch/protection" -Body $protectionBody)
        } catch {
            Write-Host "分支 $branch 保护设置失败，请确认分支存在且 token 具备管理员权限。"
        }
    }
}

function Ensure-ProjectV2 {
    if (-not $CreateProjectV2) {
        return
    }

    Write-Step "创建 GitHub Project V2：MVP-Week1"
    $ownerQuery = @"
query(\$login:String!) {
  user(login:\$login) { id login }
  organization(login:\$login) { id login }
}
"@
    $ownerData = Invoke-GitHubGraphQL -Query $ownerQuery -Variables @{ login = $Owner }
    $ownerId = $null
    if ($ownerData.user) { $ownerId = $ownerData.user.id }
    if ($ownerData.organization) { $ownerId = $ownerData.organization.id }
    if (-not $ownerId) { throw "无法解析 owner ID：$Owner" }

    $createProjectMutation = @"
mutation(\$ownerId:ID!, \$title:String!) {
  createProjectV2(input:{ownerId:\$ownerId, title:\$title}) {
    projectV2 { id title url }
  }
}
"@
    $projectData = Invoke-GitHubGraphQL -Query $createProjectMutation -Variables @{ ownerId = $ownerId; title = "MVP-Week1" }
    $project = $projectData.createProjectV2.projectV2
    Write-Host "项目已创建：$($project.url)"

    $createFieldMutation = @"
mutation(\$projectId:ID!) {
  createProjectV2Field(input:{
    projectId:\$projectId,
    dataType:SINGLE_SELECT,
    name:"看板列",
    singleSelectOptions:[
      {name:"待办", color:GRAY},
      {name:"本周", color:BLUE},
      {name:"进行中", color:YELLOW},
      {name:"评审中", color:PURPLE},
      {name:"已完成", color:GREEN}
    ]
  }) {
    projectV2Field {
      ... on ProjectV2SingleSelectField {
        id
        name
        options { id name }
      }
    }
  }
}
"@
    try {
        [void](Invoke-GitHubGraphQL -Query $createFieldMutation -Variables @{ projectId = $project.id })
    } catch {
        Write-Host "自定义看板列创建失败，可在项目设置中手动添加。"
    }
}

Write-Step "开始执行仓库初始化"
Ensure-Repo
Ensure-LocalGitAndPush
Ensure-Labels
Ensure-Milestones
Seed-Issues
Ensure-BranchProtection
Ensure-ProjectV2
Write-Step "仓库初始化执行完成"
