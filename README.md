# lab-local-rag

Offline RAG portal for a graduate research lab, designed to improve local LLM usage with reliable, source-grounded answers.

## 1. Project Goal

- Build a private GitHub-ready project skeleton in one week.
- Deliver a VPN-internal Web portal that supports:
- Group-scoped document upload (`PDF/Word/Markdown`)
- Retrieval-augmented generation (answer first, evidence second)
- Source citations and refusal when evidence is insufficient

## 2. High-Level Architecture

```mermaid
flowchart LR
  U["Lab User (VPN)"] --> W["Web Portal (frontend)"]
  W --> B["RAG API (backend)"]
  B --> A["Auth (existing lab account)"]
  B --> Q["Queue (async ingestion)"]
  Q --> P["Parser/Chunker"]
  P --> V["Vector DB"]
  B --> V
  B --> R["Reranker"]
  B --> L["Local LLM Service"]
  B --> M["PostgreSQL (metadata/audit)"]
```

## 3. Week-1 Milestones

1. M1 Basic usability: login, upload, query, citations.
2. M2 Quality & permissions: refusal policy, group isolation, admin controls.
3. M3 Rollout & review: pilot launch, metrics dashboard, tuning.

## 4. Local Quick Start

### Prerequisites

- Git 2.40+
- Docker Desktop (optional for local infra simulation)
- Python 3.11+ (backend)
- Node.js 20+ (frontend)

### First Run

```bash
git clone <your-private-repo-url>
cd lab-local-rag
cp infra/.env.example infra/.env
docker compose -f infra/docker-compose.yml up -d
```

## 5. Team Collaboration Rules

- Branching: `main` (protected), `dev`, `feature/*`
- PR policy: at least 1 reviewer, linked issue required, CI must pass
- Commit prefixes: `feat`, `fix`, `docs`, `chore`

See [CONTRIBUTING.md](CONTRIBUTING.md) for full workflow.
