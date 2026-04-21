# lab-local-rag

面向研究生实验室的离线 RAG 门户，用于提升本地大模型使用率，并提供基于来源证据的可靠回答。

## 1. 项目目标

- 在一周内完成可协作的私有 GitHub 项目骨架。
- 交付运行于 VPN 内网的 Web 门户，支持：
- 课题组范围文档上传（`PDF/Word/Markdown`）
- 检索增强生成（RAG，先回答后给依据）
- 来源引用与证据不足拒答

## 2. 高层架构

```mermaid
flowchart LR
  U["实验室用户（VPN）"] --> W["Web 门户（frontend）"]
  W --> B["RAG API（backend）"]
  B --> A["鉴权（实验室现有账号）"]
  B --> Q["队列（异步入库）"]
  Q --> P["解析/切分（Parser/Chunker）"]
  P --> V["向量库（Vector DB）"]
  B --> V
  B --> R["重排器（Reranker）"]
  B --> L["本地大模型服务（Local LLM Service）"]
  B --> M["PostgreSQL（元数据/审计）"]
```

## 3. 一周里程碑

1. M1 基础可用：登录、上传、问答、引用。
2. M2 质量与权限：拒答策略、课题组隔离、管理员能力。
3. M3 上线与复盘：试点发布、指标看板、效果调优。

## 4. 本地快速开始

### 前置依赖

- Git 2.40+
- Docker Desktop（可选，用于本地基础设施模拟）
- Python 3.11+（backend）
- Node.js 20+（frontend）

### 首次运行

```bash
git clone <your-private-repo-url>
cd lab-local-rag
cp infra/.env.example infra/.env
docker compose -f infra/docker-compose.yml up -d
```

## 5. 团队协作规则

- 分支策略：`main`（受保护）、`dev`、`feature/*`
- PR 规则：至少 1 人评审，必须关联 Issue，CI 必须通过
- 提交前缀：`feat`、`fix`、`docs`、`chore`

完整协作流程见 [CONTRIBUTING.md](CONTRIBUTING.md)。
