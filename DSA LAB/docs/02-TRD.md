# AIGuard — Technical Requirements Document (TRD)

| Field | Value |
|---|---|
| Product | AIGuard |
| Company | Bharat.ai |
| Document | TRD v1.0 |
| Status | Draft — awaiting architecture approval |
| Depends on | [01-PRD.md](./01-PRD.md) |

---

## 1. Technical goals

1. Production-quality MVP for 4 cameras with a path to 10,000+ without redesigning module boundaries.
2. Clean Architecture + Repository + DI so every engine is independently testable.
3. First app on **Bharat AI Hub** — shared kernels, app-specific rules.
4. Docker Compose deployable; Kubernetes-ready packaging later (same images).

## 2. Architecture pattern (locked pending approval)

**Choice: Modular monolith control plane + edge AI worker(s)**

| Pattern | Verdict | Why |
|---|---|---|
| Pure microservices | Rejected for MVP | Ops overhead before product-market fit |
| Serverless-only | Rejected | Long-lived RTSP + GPU/CPU inference unfit |
| Single ball-of-mud monolith | Rejected | Blocks Hub reuse |
| **Modular monolith + edge worker** | **Selected** | Clear modules, one deploy unit per plane, extract later |

### Planes

```
[Cameras] → [Edge Worker: Camera → Queue → Vision → Track → Analytics → Decision → Alert]
                      ↓ WebSocket (LAN)          ↓ Sync when online
              [Operators]              [Control Plane: API / Auth / DB / Redis / WS fanout]
```

**Tradeoff:** Two deployables (edge + API) vs one process. Chosen because offline/edge inference is a product requirement and Hub apps will share the same split.

**Approval required before changing this.**

## 3. Clean Architecture layers

```
apps/
  api/                 # FastAPI delivery
  edge_worker/         # Inference process
  web/                 # Next.js dashboard

packages/ (or src domains)
  domain/              # Entities, value objects, ports (interfaces)
  application/         # Use cases / services
  infrastructure/      # Repositories, YOLO, Redis, Postgres, OpenCV adapters
  shared/              # Logging, config, errors
```

Dependency rule: `domain ← application ← infrastructure/delivery`. Never reverse.

## 4. Module map (Hub-reusable)

| Module | Responsibility | Reuse |
|---|---|---|
| Camera Manager | Sources, reconnect, health, frame queue | Hub ingest |
| Vision Engine | YOLO detect (person/vehicle/fire/smoke) | Hub vision |
| Tracking Engine | ByteTrack IDs, lost recovery, history window | Hub tracking |
| Analytics Engine | Counts, occupancy, zone stats | Hub analytics |
| Alert Engine | Rules, severity, dedupe, history | AIGuard rules (Hub alert bus later) |
| Dashboard API | BFF for UI | App-specific |
| Auth | JWT + RBAC | Hub identity later |
| Logging | Structured logs, latency | Shared |

## 5. Justified tech stack

| Layer | Technology | Why | Tradeoff |
|---|---|---|---|
| Frontend | Next.js 15 + React + TS | App router, SSR/CSR hybrid, Hub web standard | Heavier than Vite SPA; accepted for enterprise UI |
| UI | Tailwind + shadcn/ui | Fast, accessible primitives, consistent | Design system discipline required |
| Backend | FastAPI + Pydantic | Async, OpenAPI, typed contracts | Python GIL — mitigated by process workers / GPU |
| CV | OpenCV | Capture, decode, draw | Native deps in Docker |
| Detection | Ultralytics YOLO | Production path, export options | Model license/ops ownership |
| Tracking | ByteTrack | Strong multi-object tracking baseline | Tuning per scene |
| DB | PostgreSQL | Relational integrity for users/cameras/alerts | Vertical scale first; shard later by tenant/site |
| Cache | Redis | Sessions, rate limit, pub/sub for WS fanout | Extra moving part |
| Streaming | WebSocket + RTSP | Realtime alerts; industry camera protocol | Sticky sessions / pub-sub needed at scale |
| Storage MVP | Local FS | Simple; clip retention on box | Not multi-node durable — S3 interface later |
| Deploy | Docker Compose | MVP ops | K8s later without rewriting apps |

## 6. Frontend technical requirements

| Requirement | Spec |
|---|---|
| Framework | Next.js 15 (App Router), TypeScript strict |
| Auth UX | Login → JWT in httpOnly cookie or memory+refresh (decide in impl ADR) |
| Pages | Login, Dashboard, Cameras, Alerts, History, Analytics, Settings |
| Realtime | WebSocket client with reconnect + backoff |
| State | Server components where possible; client for live tiles/alerts |
| A11y | Keyboard nav for alert acknowledge; contrast for severity |

## 7. Backend technical requirements

| Requirement | Spec |
|---|---|
| API style | REST `/api/v1/*` + WS `/ws/v1/*` |
| Validation | Pydantic v2 models |
| Auth | JWT access tokens; role claims `admin\|operator\|viewer` |
| DI | Explicit composition root / FastAPI Depends |
| Repositories | Interfaces in domain; SQLAlchemy/asyncpg impl in infra |
| Errors | Problem+JSON or consistent `{code,message,details}` |
| CORS | Explicit allowlist |
| Rate limit | Redis-backed on auth + alert ack endpoints |

## 8. AI / CV technical requirements

| Requirement | Spec |
|---|---|
| Classes (MVP) | person, vehicle*, fire, smoke |
| Output | bbox xyxy, class, confidence, track_id (when tracked) |
| Queue | Bounded frame queue; drop-oldest under backpressure |
| Latency budget | Capture→alert p95 ≤ 2s on reference hardware |
| FPS | Configurable target (default ≥10 detect FPS/camera @ 4 cams) |
| Models | Versioned artifact path; checksum logged at load |
| Fire/smoke | Dedicated weights or multi-class model — config-selectable |
| Drawing | Optional annotated JPEG/WebP for UI thumbnails |

\*vehicle = map YOLO vehicle classes to product label `vehicle`.

## 9. Camera Manager requirements

| Capability | Spec |
|---|---|
| Sources | USB index, RTSP URL, video file path |
| Multi-camera | ≥4 concurrent |
| Status | `online`, `reconnecting`, `offline`, `degraded` |
| Reconnect | Exponential backoff with jitter; max cap |
| Frame queue | Per-camera bounded queue; metrics on drops |
| Health | Last frame timestamp, FPS measured, error reason |

ONVIF: adapter interface reserved; discovery UI deferred.

## 10. Alert Engine requirements

| Rule | Trigger | Severity default |
|---|---|---|
| Restricted intrusion | Track enters zone | high |
| Fire | fire conf ≥ threshold | critical |
| Smoke | smoke conf ≥ threshold | critical |
| Loitering | person in zone ≥ N seconds | medium |
| Motion | configurable; off by default if noisy | low |

Dedupe: same `(camera_id, rule, track_id|zone)` within window → update not spam.

## 11. Non-functional requirements

| NFR | Target |
|---|---|
| Latency | Alert p95 ≤ 2s |
| Performance | 4 cams on single edge box (GPU preferred) |
| Scalability | Horizontal edge workers; CP stateless behind Redis pub/sub |
| Maintainability | One responsibility per file; coverage on domain/app layers |
| Security | JWT, RBAC, secrets via env, audit logs for authz mutations |
| Containerized | Multi-stage Dockerfiles; Compose for local/prod-like |
| Observability | Structured JSON logs: error, warn, performance, latency |

## 12. Security requirements

- Password hashing: Argon2id or bcrypt
- RBAC enforced in application layer, not only UI
- Camera credentials encrypted at rest (Fernet/KMS later; MVP: encrypt with app secret)
- No secrets in git
- Audit log for login failures, role changes, camera credential updates
- WS auth via token on connect

## 13. Hosting & deployment

| Env | Spec |
|---|---|
| Local/MVP | Docker Compose: `api`, `edge`, `web`, `postgres`, `redis` |
| Storage | Volume for clips + models |
| Future | S3-compatible for clips; K8s Deployments for api/edge/web |

## 14. Testing requirements (technical)

| Type | Scope |
|---|---|
| Unit | Domain rules, dedupe, zone intersection, RBAC |
| Integration | API + DB; WS alert path with fake vision |
| Performance | Pipeline FPS/latency bench on fixture video |
| Stress | Queue full, 4 file sources max rate |
| Camera failure | RTSP drop simulation → reconnect states |
| False positive | Fixture scenarios + threshold sensitivity |

## 15. Folder structure (target — approval before codegen)

```
aiguard/
  apps/
    api/                 # FastAPI control plane
    edge_worker/         # Camera + AI pipeline process
    web/                 # Next.js 15 dashboard
  packages/
    aiguard_domain/      # Entities, ports
    aiguard_application/ # Use cases
    aiguard_infrastructure/
    bharat_hub_kernel/   # Shared Hub primitives (future extract)
  deploy/
    docker/
    compose/
  docs/                  # This planning package
  tests/
    unit/
    integration/
    performance/
    stress/
  models/                # Gitignored weights; README for fetch
  scripts/
  README.md
```

### Folder rationale

| Path | Why |
|---|---|
| `apps/*` | Deployable processes |
| `packages/*` | Independently testable libraries |
| `bharat_hub_kernel` | Force Hub reuse boundary early |
| `deploy/` | Compose/K8s stay out of app code |
| `tests/` | Mirror layers; no orphan test hacks in src |

## 16. Open technical decisions (need approval)

1. JWT storage: httpOnly cookie vs bearer in memory
2. ORM: SQLAlchemy 2.0 async vs raw asyncpg
3. Fire/smoke weights source and license
4. Annotated stream: MJPEG vs WS binary frames vs thumbnail-on-alert only
5. Single Compose profile vs separate edge-only profile for air-gapped sites

## 17. Approval gate

Do **not** scaffold code until this TRD’s architecture pattern and folder structure are approved.
