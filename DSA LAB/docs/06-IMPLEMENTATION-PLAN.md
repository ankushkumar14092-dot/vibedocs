# AIGuard — Implementation Plan


| Field      | Value                               |
| ---------- | ----------------------------------- |
| Product    | AIGuard                             |
| Company    | Bharat.ai                           |
| Document   | Implementation Plan v1.0            |
| Depends on | Docs 01–05                          |
| Rule       | Architecture frozen; M0 scaffold authorized; no M1 until M0 accepted |


---

## 1. Execution strategy

Build **independently deployable milestones**. Each milestone ends with:

1. Architecture note (what changed — should be none without approval)
2. Design decisions + tradeoffs
3. Code + tests for that slice only
4. Docs update
5. **Stop for review**

Stack and module boundaries are fixed by [02-TRD.md](./02-TRD.md). Reuse modules; never duplicate alert/zone/RBAC logic.

## 2. Rough timeline (indicative)


| Milestone | Name                                | Duration (ideal) | Deployable?                  |
| --------- | ----------------------------------- | ---------------- | ---------------------------- |
| M0        | Planning freeze + repo skeleton     | 1–2 days         | Docs + empty packages        |
| M1        | Platform foundation (API, DB, Auth) | 4–6 days         | API + Postgres + login       |
| M2        | Camera Manager                      | 3–5 days         | Ingest 4 sources, status API |
| M3        | Vision + Tracking                   | 5–7 days         | Detections on file/RTSP      |
| M4        | Analytics + Alert Engine            | 4–6 days         | Intrusion/fire/smoke alerts  |
| M5        | Dashboard API + WebSocket           | 3–4 days         | Live alerts to clients       |
| M6        | Next.js Dashboard UI                | 6–8 days         | Full MVP screens             |
| M7        | Hardening + Compose prod profile    | 3–5 days         | Docker MVP release           |
| M8        | Test & docs gate                    | 3–4 days         | QA pack + guides             |


**MVP target:** ~5–7 weeks calendar for a small senior team; adjust to staffing.

## 3. Milestones detail



### Milestone 0 — Planning freeze + repo skeleton

**Deliverables**

- [x] PRD, TRD, App Flow, UI/UX Brief, Backend Schema, Implementation Plan (+ HLD/LLD)
- [x] Explicit written approval of architecture (modular monolith CP + edge worker) — CTO sign-off 2026-08-01
- [x] Folder skeleton after approval (empty packages + Compose stubs; no business logic)
- [x] `AGENTS.md` + `CONTRIBUTING.md` engineering guides
- [x] Smoke tests + CI workflow (ruff + pytest)

**Exit criteria:** M0 acceptance checklist (structure, imports, Compose, `.env.example`, README, CI, no business logic) reviewed and accepted before M1.

**Status:** Scaffold complete — M0 accepted (Compose healthy 2026-08-02). M1 coding authorized.

---



### Milestone 1 — Platform foundation

**Architecture:** Control-plane API with Clean Architecture layers; JWT + RBAC; Alembic schema.

**Includes**

- [x] `apps/api` FastAPI app + DI composition root
- [x] Domain: User, Role, Tenant (+ Permission)
- [x] Repositories + Postgres
- [x] `POST /api/v1/auth/login`, `GET /api/v1/auth/me`
- [x] Seed admin + roles
- [x] Structured JSON logging
- [x] Unit tests: password hash, RBAC checks, JWT
- [x] Integration tests: login + `/me` auth paths
- [x] ADR-001: Bearer JWT + SQLAlchemy 2 async

**Deployable:** API + Postgres (+ Redis health ping) via Compose.

**Tradeoff:** Cookie vs bearer JWT — **Bearer chosen** ([docs/adr/001-jwt-bearer-and-sqlalchemy.md](./adr/001-jwt-bearer-and-sqlalchemy.md)).

**Status:** Implemented — **stop for M1 review**. M2 blocked until acceptance.

---



### Milestone 2 — Camera Manager

**Architecture:** Port `CameraSourceAdapter`; implementations USB/RTSP/File; `CameraManager` + bounded `FrameQueue`; reconnect policy.

**Includes**

- CRUD cameras (Admin)
- Edge worker reads camera config
- Status reporting `online|reconnecting|offline|degraded`
- Metrics: queue depth, drop count, last_frame_at
- Tests: fake source, reconnect backoff, queue drop-oldest

**Deployable:** Edge process + API camera APIs; file source demo.

**Tradeoff:** Poll config vs push control channel — MVP poll every N seconds (simpler); push later.

---



### Milestone 3 — Vision Engine + Tracking Engine

**Architecture:** `VisionEngine` (Ultralytics YOLO) → `TrackingEngine` (ByteTrack); versioned model path.

**Includes**

- Person, vehicle, fire, smoke classes (config map)
- Detection persistence (sampled or on-alert to control volume)
- Bounding boxes + confidence + track_id
- Performance logs (infer_ms, track_ms)
- Tests: fixture frames; mock model for CI without GPU
- Bench script: FPS/latency on sample video

**Deployable:** Annotated detections on 4 file/RTSP cameras.

**Tradeoff:** Persist every detection vs alert-linked only — MVP: persist sampled detections + full on alert evidence.

---



### Milestone 4 — Analytics + Alert Engine

**Architecture:** Pure rule evaluation in domain; AlertEngine dedupe; zone point-in-polygon.

**Includes**

- Zone CRUD + polygon storage
- Rules: intrusion, fire, smoke (+ loitering/motion flags)
- Severity + alert history
- Analytics aggregates: people/vehicle counts, occupancy hooks
- Tests: zone intersection, dedupe window, false-positive fixtures

**Deployable:** Alerts written to DB without UI polish.

---



### Milestone 5 — Dashboard API + WebSocket

**Architecture:** BFF REST + Redis pub/sub → WS fanout; RBAC on subscribe.

**Includes**

- Live camera status, alerts, events, statistics endpoints
- WS events per App Flow
- Rate limits on ack/login
- Integration tests: alert create → WS receive

**Deployable:** Any WS client can operate the SOC feed.

---



### Milestone 6 — Web Dashboard

**Architecture:** Next.js 15 App Router; shadcn; tokens from UI/UX Brief.

**Includes**

- Pages: Login, Dashboard, Cameras, Alerts, History, Analytics, Settings
- Zone editor
- Live alert feed
- Role-gated UI
- Component tests / Playwright smoke (login + alert list)

**Deployable:** Full MVP UX against Compose stack.

---



### Milestone 7 — Hardening & Docker

**Includes**

- Multi-stage Dockerfiles; Compose prod profile
- Healthchecks; restart policies
- Secret via env; credential encryption
- Storage full + camera failure behaviors
- Stress: 4× file sources; queue pressure
- Security pass: authz matrix, headers

**Deployable:** `docker compose up` MVP for customer pilot.

---



### Milestone 8 — Test & documentation gate

**Includes**

- Unit / integration / performance / stress / camera failure / FP tests green on CI
- README, Architecture, API docs, Deployment, Developer, Testing guides
- Model fetch instructions
- Known limitations list (ONVIF UI, S3, K8s)

**Exit:** MVP release candidate.

## 4. Testing strategy (cross-cutting)


| Layer          | When                                |
| -------------- | ----------------------------------- |
| Unit           | Every milestone touching domain/app |
| Integration    | M1+ for API/DB; M5 for WS           |
| Performance    | M3 bench; M7 regression             |
| Stress         | M7                                  |
| Camera failure | M2, M7                              |
| False positive | M4 fixtures                         |
| E2E smoke      | M6–M8                               |


CI runs unit + integration with CPU mock model; GPU benches are nightly/manual.

## 5. Deployment steps (MVP)

1. Provision host with Docker + NVIDIA runtime (if GPU).
2. Configure `.env` (DB, JWT secret, admin bootstrap, model path).
3. `docker compose -f deploy/compose/docker-compose.yml up -d`.
4. Run migrations (API entrypoint).
5. Verify `/health`, login, attach 4 cameras.
6. Confirm alert path with file fixture.
7. Backup volume cron.

Future: push same images to registry; K8s Deployments for `api`/`web`; DaemonSet/Deployment per site for `edge_worker`.

## 6. Hub reuse checkpoints


| Checkpoint | Action                                                         |
| ---------- | -------------------------------------------------------------- |
| After M2   | Extract `CameraSourceAdapter` + queue into `bharat_hub_kernel` |
| After M3   | Vision/Tracking ports stable for Factory/Airport               |
| After M4   | Alert bus interface (AIGuard rules stay app-specific)          |
| After M8   | ADR: Hub packaging for SmartFlow AI                            |




## 7. Risk register (delivery)


| Risk                         | Mitigation                                |
| ---------------------------- | ----------------------------------------- |
| YOLO fire/smoke quality      | Eval set before pilot; tunable thresholds |
| Scope creep (ONVIF, face ID) | Park behind PRD defer list                |
| Single engineer bottleneck   | Strict milestone reviews                  |
| Premature microservices      | Forbidden without approval                |




## 8. Definition of Done (every milestone)

- [ ] Architecture unchanged or ADR approved
- [ ] Tradeoffs written before code
- [ ] Production-ready code (no placeholders)
- [ ] Unit tests for new domain logic
- [ ] Integration tests where I/O involved
- [ ] Structured logs for errors/perf
- [ ] Docs touched if contracts changed
- [ ] Review stop acknowledged



## 9. Immediate next action

1. **Review & accept M1** (login + `/me` + migrations + tests).
2. On M1 acceptance only: kick off **Milestone 2** (Camera Manager).
3. Rule: **Do not work on Milestone N+1 until Milestone N is reviewed, tested, and accepted.**

## 10. Approval signature


| Role                     | Name              | Date       | Decision                          |
| ------------------------ | ----------------- | ---------- | --------------------------------- |
| Product (Bharat.ai)      | (chat approval)   | 2026-08-01 | Approve — architecture freeze     |
| Architecture / CTO proxy | (chat CTO verdict)| 2026-08-01 | Approve — authorize M0 only       |
| Eng lead                 |                   |            | Pending M0 scaffold acceptance    |


