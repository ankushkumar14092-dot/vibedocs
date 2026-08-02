# Contributing to AIGuard

Engineering workflow for Bharat.ai / AIGuard. Read [`AGENTS.md`](AGENTS.md) first.

---

## Prerequisites

- Docker + Docker Compose
- Python 3.12+
- Node.js 20+ (required from M6 for `apps/web`; optional in M0)
- Copy `.env.example` → `.env` and fill secrets locally (never commit `.env`)

---

## Branch naming

| Pattern | Use |
|---------|-----|
| `feat/m{N}-short-desc` | Milestone feature work (e.g. `feat/m1-auth`) |
| `fix/m{N}-short-desc` | Bugfix within a milestone |
| `chore/...` | Tooling, CI, docs-only |
| `docs/...` | Documentation-only |

Prefer one milestone per branch. Do not mix M{N} and M{N+1} in the same PR.

---

## Commit messages

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
feat(api): add POST /auth/login
fix(edge): reconnect backoff jitter
test(domain): cover point_in_polygon
chore(ci): add ruff to workflow
docs: mark M0 complete
```

Scope examples: `api`, `edge`, `web`, `domain`, `infra`, `compose`, `ci`.

---

## Local setup (M0+)

```bash
cp .env.example .env
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest
ruff check .

docker compose -f deploy/compose/docker-compose.yml up --build -d
curl -s http://localhost:8000/health
```

Stop stack: `docker compose -f deploy/compose/docker-compose.yml down`.

---

## Testing requirements

| Layer | When |
|-------|------|
| Unit | Every change to domain/application |
| Integration | API/DB, WS paths (M1+) |
| Smoke | Package imports + `/health` (M0+) |
| Performance / stress | M3 / M7 benches |

CI must stay green: **ruff** + **pytest**. Do not merge with failing checks.

---

## Formatting & linting

| Stack | Tool |
|-------|------|
| Python | `ruff check` / `ruff format` (config in `pyproject.toml`) |
| Web (M6+) | ESLint + Prettier (added with Next.js app) |

Run before push:

```bash
ruff check .
ruff format .
pytest
```

---

## Pull request checklist

- [ ] Targets current approved milestone only
- [ ] Architecture unchanged **or** ADR linked and approved
- [ ] Tests added/updated for new behavior
- [ ] No secrets or model weights committed
- [ ] `ruff` + `pytest` pass locally
- [ ] Docs updated if API/contracts changed
- [ ] Stub/deferred code clearly labeled (milestone)

---

## Code review checklist

- [ ] Dependency rule respected (domain clean)
- [ ] No duplicated alert/zone/RBAC logic
- [ ] Repositories filter `tenant_id` where applicable
- [ ] Errors/logs are structured and useful
- [ ] UI (if touched) matches UI/UX Brief — no vibe-code aesthetics
- [ ] Failure modes considered (camera drop, queue full, etc.)

---

## Milestone review gate

After a milestone PR merges and acceptance checklist passes:

1. Record review in Implementation Plan / release notes.
2. **Do not start the next milestone** until product/eng lead accepts.
3. Open the next milestone branch only after that acceptance.

---

## Security

- Passwords: Argon2id or bcrypt only (never plaintext)
- Camera credentials: encrypted at rest; masked in API responses
- JWT + RBAC enforced in application layer, not only UI
- Report suspected secret leaks immediately; rotate and purge history if needed
