# AIGuard — Agent & Engineering Rules

Repository-wide rules for humans and AI coding agents. These override convenience when they conflict with speed.

Product docs live in [`docs/`](docs/). Architecture is **frozen** as of Milestone 0 approval. Change it only via ADR + review.

---

## Architecture (non-negotiable)

1. **Clean Architecture** — dependency rule: `domain ← application ← infrastructure / delivery`. Never reverse.
2. **Modular monolith control plane + edge worker** — do not merge edge + API into one process without an approved ADR.
3. **SOLID** — one responsibility per module/file; depend on ports (interfaces), not concrete adapters in domain/application.
4. **No duplicated business logic** — alert rules, zone geometry, RBAC, and dedupe live in one place (`aiguard_domain` / application use cases). UI and adapters call them; they do not reimplement them.
5. **Domain never imports infrastructure** — no FastAPI, SQLAlchemy, OpenCV, YOLO, Redis, or Next.js inside `aiguard_domain` or `bharat_hub_kernel` ports.
6. **Hub-first boundaries** — reusable ingest/vision/tracking/messaging contracts belong in `bharat_hub_kernel`; AIGuard-specific rules stay in `aiguard_*`.
7. **Tenant isolation** — every tenant-owned query filters `tenant_id` in repositories.

---

## Milestone discipline

1. Implement **only the current milestone** from [`docs/06-IMPLEMENTATION-PLAN.md`](docs/06-IMPLEMENTATION-PLAN.md).
2. **Do not start Milestone N+1 until Milestone N is reviewed, tested, and accepted.**
3. After each milestone: update docs if contracts changed, then **stop for review**.
4. No production business logic in M0 (skeleton only). Stubs must be explicitly labeled deferred (e.g. "M6").

---

## Quality bar

1. **Every feature includes tests** — unit for domain/application; integration where I/O is involved.
2. **No placeholder "fake" features** — do not leave TODOs that pretend to implement auth, vision, or alerts.
3. **Structured logging** — JSON-friendly logs for errors, warnings, performance, latency (from M1+).
4. **Secrets** — never commit `.env`, credentials, or model weights; use `.env.example`.
5. **UI contract** — `apps/web` must follow [`docs/04-UI-UX-BRIEF.md`](docs/04-UI-UX-BRIEF.md) (quiet premium SOC; no purple-glow / vibe-code aesthetics).

---

## ADR required when

- Changing planes (edge vs CP), package boundaries, or stack choices in TRD/HLD
- Replacing Postgres/Redis/YOLO/ByteTrack/Compose-first strategy
- Altering alert status machine, camera status machine, or auth model

Open an ADR under `docs/adr/` (create when first needed) and get approval before coding the change.

---

## Package map (quick)

| Path | Role |
|------|------|
| `apps/api` | FastAPI delivery (thin) |
| `apps/edge_worker` | Ingest + AI pipeline process |
| `apps/web` | Next.js dashboard |
| `packages/aiguard_domain` | Entities, ports, pure rules |
| `packages/aiguard_application` | Use cases |
| `packages/aiguard_infrastructure` | Adapters |
| `packages/bharat_hub_kernel` | Cross-product ports |
| `packages/aiguard_shared` | Config, errors, logging helpers |
| `tests/` | Mirror layers; no orphan hacks |

When unsure, read LLD ([`docs/08-LLD.md`](docs/08-LLD.md)) before inventing structure.
