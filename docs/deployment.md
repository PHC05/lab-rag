# Deployment Notes

## Network

- All services are deployed in lab servers behind VPN.
- Users must connect VPN before accessing the Web portal.

## Service Layout

- `frontend`: internal web entry
- `backend`: API + orchestration
- `worker`: ingestion and indexing
- `qdrant`: vector storage
- `postgres`: metadata and audit logs
- `redis`: queue broker

## Security Baseline

- Reuse existing lab account system.
- Enforce group-level authorization in API and retrieval.
- Keep audit logs for uploads, deletions, and Q&A requests.

## Rollout

1. Pilot group (10-20 users)
2. Collect low-confidence and no-answer queries
3. Tune chunking/retrieval/prompt
4. Expand to all groups

