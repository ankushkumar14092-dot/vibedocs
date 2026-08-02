# AIGuard — Low-Level Design (LLD)

| Field | Value |
|---|---|
| Product | AIGuard |
| Company | Bharat.ai |
| Document | LLD v1.0 |
| Status | Draft — awaiting architecture approval |
| Depends on | [07-HLD.md](./07-HLD.md), [02-TRD.md](./02-TRD.md), [05-BACKEND-SCHEMA.md](./05-BACKEND-SCHEMA.md) |
| Companion | [07-HLD.md](./07-HLD.md) |

---

## 1. Purpose

This LLD defines **modules, ports (interfaces), key classes, internal sequences, package layout, and failure handling** inside the HLD boundaries.

**Rules**
- Clean Architecture + Repository + DI
- One responsibility per file
- Independently testable modules
- No duplicate business logic
- No architecture change without approval

---

## 2. Package / folder structure (detailed)

```
aiguard/
  apps/
    api/                          # FastAPI delivery (control plane)
      main.py
      deps.py                     # composition root / DI
      routers/
      websocket/
    edge_worker/                  # ingest + AI pipeline process
      main.py
      pipeline.py
      deps.py
    web/                          # Next.js 15 dashboard
      app/
      components/
      lib/
  packages/
    bharat_hub_kernel/            # reusable Hub ports (future extract)
      camera/
      vision/
      tracking/
      messaging/
    aiguard_domain/               # entities, value objects, ports
      entities/
      value_objects/
      ports/
      rules/                      # intrusion, fire, smoke pure functions
    aiguard_application/          # use cases
      auth/
      cameras/
      zones/
      alerts/
      analytics/
    aiguard_infrastructure/
      persistence/                # SQL repositories
      vision/                     # Ultralytics YOLO adapter
      tracking/                   # ByteTrack adapter
      camera/                     # OpenCV USB/RTSP/File adapters
      cache/                      # Redis
      storage/                    # local FS (S3 port later)
      logging/
    aiguard_shared/
      config/
      errors/
      logging.py
  deploy/
    docker/
    compose/
  tests/
    unit/
    integration/
    performance/
    stress/
  docs/
  models/                         # gitignored weights
```

### Folder rationale

| Path | Responsibility |
|---|---|
| `apps/*` | Process entrypoints only — thin |
| `aiguard_domain` | Zero framework deps; pure rules |
| `aiguard_application` | Orchestration / use cases |
| `aiguard_infrastructure` | Adapters implementing ports |
| `bharat_hub_kernel` | Cross-product contracts |
| `tests/*` | Mirror packages; no logic in tests-only hacks |

---

## 3. Component LLD (modules + ports)

```mermaid
flowchart TB
  subgraph Edge
    CM["CameraManager"]
    CSA["CameraSourceAdapter<<port>>"]
    FQ["FrameQueue"]
    IP["InferencePipeline"]
    VE["VisionEngine<<port>>"]
    TE["TrackingEngine<<port>>"]
    AE["AnalyticsEngine"]
    DE["DecisionEngine"]
    ALE["AlertEngine"]
    SE["SyncAgent"]
  end

  subgraph Adapters
    USB["UsbAdapter"]
    RTSP["RtspAdapter"]
    FILE["FileAdapter"]
    YOLO["YoloVisionAdapter"]
    BT["ByteTrackAdapter"]
  end

  CM --> CSA
  USB -.-> CSA
  RTSP -.-> CSA
  FILE -.-> CSA
  CM --> FQ --> IP
  IP --> VE --> TE --> AE --> DE --> ALE --> SE
  YOLO -.-> VE
  BT -.-> TE
```

---

## 4. Class diagram (edge intelligence)

```mermaid
classDiagram
  class CameraManager {
    +register(camera: CameraConfig)
    +start(cameraId)
    +stop(cameraId)
    +health() CameraHealth[]
  }

  class CameraSourceAdapter {
    <<interface>>
    +open()
    +read_frame() Frame
    +close()
    +capabilities() SourceCaps
  }

  class FrameQueue {
    +push(frame)
    +pop() Frame
    +depth() int
    -max_depth
    -drop_oldest
  }

  class InferencePipeline {
    +run_forever()
    +submit(frame)
  }

  class VisionEngine {
    <<interface>>
    +detect(frame) Detection[]
    +load(model_ref)
  }

  class TrackingEngine {
    <<interface>>
    +update(detections) Track[]
  }

  class AnalyticsEngine {
    +update(tracks, zones) FrameStats
  }

  class DecisionEngine {
    +evaluate(ctx: DecisionContext) Decision[]
  }

  class AlertEngine {
    +emit(decision)
    +dedupe(key, window)
  }

  class AlertRepository {
    <<interface>>
    +save(alert)
    +ack(alertId, userId, note)
  }

  CameraManager --> CameraSourceAdapter
  CameraManager --> FrameQueue
  FrameQueue --> InferencePipeline
  InferencePipeline --> VisionEngine
  InferencePipeline --> TrackingEngine
  InferencePipeline --> AnalyticsEngine
  InferencePipeline --> DecisionEngine
  DecisionEngine --> AlertEngine
  AlertEngine --> AlertRepository
```

---

## 5. Control-plane class sketch

| Component | Responsibility |
|---|---|
| `AuthService` | Login, JWT issue/validate |
| `RbacPolicy` | Permission checks |
| `CameraService` | CRUD + enable; never talks to OpenCV directly |
| `ZoneService` | Polygon zones per camera |
| `AlertService` | List/filter/ack; subscribe fanout |
| `AnalyticsService` | Aggregates from DB/cache |
| `*Repository` ports | Persistence abstraction |
| `WsGateway` | Authenticated subscriptions; Redis → sockets |
| `AuditLogger` | Security-relevant actions |

Dependency direction: Router → Use case → Port ← Infrastructure adapter.

---

## 6. Sequence — frame to alert

```mermaid
sequenceDiagram
  participant Src as SourceAdapter
  participant CM as CameraManager
  participant FQ as FrameQueue
  participant IP as InferencePipeline
  participant VE as VisionEngine
  participant TE as TrackingEngine
  participant AN as AnalyticsEngine
  participant DE as DecisionEngine
  participant AL as AlertEngine
  participant Repo as AlertRepository
  participant Bus as RedisPubSub
  participant WS as WsGateway
  participant UI as Dashboard

  Src->>CM: Frame
  CM->>FQ: push
  alt queue full
    FQ-->>CM: drop oldest + metric
  end
  FQ->>IP: pop
  IP->>VE: detect
  VE-->>IP: Detection[]
  IP->>TE: update
  TE-->>IP: Track[]
  IP->>AN: update
  AN-->>IP: FrameStats
  IP->>DE: evaluate(tracks, zones, rules)
  DE-->>IP: Decision[]
  IP->>AL: emit
  AL->>AL: dedupe
  AL->>Repo: save Alert
  AL->>Bus: publish alert.created
  Bus->>WS: fanout
  WS->>UI: alert.created
```

---

## 7. Sequence — login + RBAC

```mermaid
sequenceDiagram
  participant UI as Web
  participant API as AuthRouter
  participant Svc as AuthService
  participant Repo as UserRepository
  participant RBAC as RbacPolicy

  UI->>API: POST /api/v1/auth/login
  API->>Svc: login(email, password)
  Svc->>Repo: get_by_email
  Svc->>Svc: verify hash
  Svc-->>API: JWT + roles
  API-->>UI: tokens / session
  UI->>API: GET /api/v1/alerts
  API->>RBAC: require(alert:read)
  RBAC-->>API: allow/deny
```

---

## 8. Domain rules (pure, unit-tested)

| Rule module | Input | Output |
|---|---|---|
| `point_in_polygon` | point, zone.polygon | bool |
| `intrusion_rule` | tracks, restricted zones | Decision[] |
| `fire_smoke_rule` | detections, thresholds | Decision[] |
| `loitering_rule` | track dwell in zone, duration | Decision[] |
| `alert_dedupe` | key, window, store | emit \| update \| suppress |

No OpenCV/YOLO imports inside `aiguard_domain`.

---

## 9. API surface (LLD contract)

### REST (prefix `/api/v1`)

| Method | Path | Roles | Notes |
|---|---|---|---|
| POST | `/auth/login` | public | JWT |
| GET | `/auth/me` | auth | profile + roles |
| GET/POST | `/cameras` | read all / write admin | |
| PATCH | `/cameras/{id}` | admin | |
| GET/PUT | `/cameras/{id}/zones` | read all / write admin | |
| GET | `/alerts` | auth | filters |
| POST | `/alerts/{id}/ack` | admin, operator | |
| GET | `/events` | auth | |
| GET | `/analytics/summary` | auth | |
| GET | `/health` | public | liveness |

### WebSocket `/ws/v1/events`

| Event | Payload (logical) |
|---|---|
| `camera.status` | cameraId, status, reason, ts |
| `alert.created` | alert summary |
| `alert.updated` | id, status |
| `stats.tick` | counts window |
| `system.health` | edge/api flags |

Auth: token on connect; subscribe scoped by `tenant_id`.

---

## 10. State machines

### Camera status

```mermaid
stateDiagram-v2
  [*] --> offline
  offline --> reconnecting: start/open
  reconnecting --> online: frame OK
  online --> degraded: high drop / slow
  degraded --> online: recovered
  online --> reconnecting: read error
  reconnecting --> offline: max backoff
  online --> offline: stop/disable
```

### Alert status

```mermaid
stateDiagram-v2
  [*] --> open
  open --> acknowledged: ack
  open --> suppressed: dedupe/admin
  acknowledged --> resolved: resolve/expiry
  suppressed --> [*]
  resolved --> [*]
```

---

## 11. Failure & recovery (LLD)

| Failure | Behavior | Recovery |
|---|---|---|
| Camera disconnect | status `reconnecting`; backoff open | Return to `online` on frames |
| Network to CP down | edge local queue; local inference continues | SyncAgent drain |
| Postgres down | API 503; edge buffers alerts locally | Replay on restore |
| Model crash | worker restart policy; health critical | Docker restart + alert |
| False positive spike | raise thresholds / disable noisy rule | Admin settings |
| Storage full | stop clips; keep alert metadata; system alert | Free volume / retention job |
| CPU overload | drop-oldest frames; reduce FPS target | Autoscale edge / lower res |
| GPU unavailable | CPU YOLO path if configured | Degraded FPS banner |
| API restart | WS reconnect client backoff | Stateless API + Redis |

---

## 12. DI composition (sketch)

```
Edge composition root:
  adapters = {usb, rtsp, file}
  vision = YoloVisionAdapter(settings.model_path)
  tracker = ByteTrackAdapter(settings.tracker)
  camera_manager = CameraManager(adapters, FrameQueue)
  pipeline = InferencePipeline(vision, tracker, analytics, decision, alert)
  alert_engine = AlertEngine(AlertRepository, DedupeStore, Publisher)

API composition root:
  FastAPI Depends → use cases → repositories (async session)
```

---

## 13. Performance notes (module-level)

| Module | Budget / note |
|---|---|
| FrameQueue | Bound depth (e.g. 2–8/camera); never unbounded |
| Vision | Batch optional later; MVP per-frame; log `infer_ms` |
| Tracking | O(tracks); reset on camera restart |
| Alert dedupe | Redis TTL or in-memory edge + CP confirm |
| DB writes | Sample detections; always persist alerts |

---

## 14. Security notes (module-level)

| Module | Control |
|---|---|
| Auth | Argon2/bcrypt; short-lived JWT |
| Cameras | Encrypt credentials; mask in API responses |
| Repositories | Always filter `tenant_id` |
| WS | Auth before subscribe; role on ack endpoints |
| Audit | Login fail, role change, camera secret update |

---

## 15. Test map per module

| Module | Unit | Integration | Special |
|---|---|---|---|
| Domain rules | ✓ | | FP fixtures |
| Camera Manager | fake adapter | | reconnect, queue drop |
| Vision | mock model | | bench video |
| Tracking | synthetic dets | | ID continuity |
| Alert Engine | dedupe/severity | DB save | alert storm |
| API/RBAC | policy | login/ack | | 
| WS | | publish→receive | |

---

## 16. Approval gate

LLD implements HLD; it may refine internals but **must not** merge edge+CP into one process, remove `tenant_id`, or bypass ports for YOLO/OpenCV inside domain.

| Role | Decision |
|---|---|
| Tech lead | Approve / Changes |
| Architecture | Approve / Changes |
