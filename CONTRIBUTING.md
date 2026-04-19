# Contributing Guide

## Branch Strategy

- `main`: protected, production-ready only.
- `dev`: protected integration branch for the current milestone.
- `feature/*`: short-lived feature branches.

## Pull Request Rules

- PR target is `dev` by default.
- At least 1 reviewer approval is required.
- Linked issue is required in PR description.
- CI checks must pass before merge.

## Commit Convention

Use prefix + short description:

- `feat:` new feature
- `fix:` bug fix
- `docs:` documentation
- `chore:` maintenance

Examples:

- `feat: add group-scoped upload endpoint`
- `fix: enforce citation fallback on low confidence`

## Definition of Done

- Acceptance criteria from issue are implemented.
- Tests or verification steps are added.
- Docs are updated if behavior changes.
- No secrets or credentials in commits.

