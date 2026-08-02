# AIGuard

Intelligent CCTV security for **Bharat.ai** — first application on **Bharat AI Hub**.

Transforms existing cameras into an AI layer that detects people, vehicles, fire, and smoke; enforces restricted zones; and delivers real-time alerts.

| Status | Milestone 1 complete — **awaiting M1 review before M2** |
|--------|------------------------------------------------------------------|
| Stack | Next.js 15 · FastAPI · PostgreSQL · Redis · YOLO · ByteTrack · Compose |
| Docs | [`docs/`](docs/) |

---

## Documentation

| Doc | Purpose |
|-----|---------|
| [01-PRD](docs/01-PRD.md) | Product requirements |
| [02-TRD](docs/02-TRD.md) | Technical requirements |
| [03-APP-FLOW](docs/03-APP-FLOW.md) | Screens & journeys |
| [04-UI-UX-BRIEF](docs/04-UI-UX-BRIEF.md) | UI contract |
| [05-BACKEND-SCHEMA](docs/05-BACKEND-SCHEMA.md) | Postgres / Redis |
| [06-IMPLEMENTATION-PLAN](docs/06-IMPLEMENTATION-PLAN.md) | Milestones M0–M8 |
| [07-HLD](docs/07-HLD.md) | High-level design |
| [08-LLD](docs/08-LLD.md) | Low-level design |

Engineering rules: [`AGENTS.md`](AGENTS.md) · Workflow: [`CONTRIBUTING.md`](CONTRIBUTING.md)

---

## Repository layout (M0)

```
apps/api            FastAPI control plane (health stub)
apps/edge_worker    Edge process stub (no CV yet)
apps/web            Static placeholder until M6 Next.js
packages/           Clean Architecture libraries (empty)
deploy/compose      Docker Compose
deploy/docker       Dockerfiles
tests/              unit / integration / performance / stress
models/             gitignored weights
docs/               planning package (frozen)
```

---

## Local setup

```bash
cp .env.example .env
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

pytest
ruff check .

docker compose -f deploy/compose/docker-compose.yml up --build -d
curl -s http://localhost:8000/health
# Login (M1):
curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"admin@bharat.ai","password":"change_me_admin_password"}'
# Web placeholder: http://localhost:8080
```

Stop: `docker compose -f deploy/compose/docker-compose.yml down`

Requires **Docker Desktop** (or equivalent) for Compose. Without it, Python smoke tests (`pytest` / `ruff`) still validate the skeleton.

---

## Milestone gate

**Do not start M2 (Camera Manager) until M1 is reviewed and accepted.**  
Architecture: modular monolith control plane + edge worker — frozen. Auth: Bearer JWT (ADR-001).
