# AIGuard — Product Requirements Document (PRD)

| Field | Value |
|---|---|
| Product | AIGuard |
| Company | Bharat.ai |
| Platform | Bharat AI Hub (first application) |
| Document | PRD v1.0 |
| Status | Draft for architecture approval |
| Scope | MVP (Phase 1) + reuse path for Hub products |

---

## 1. Problem statement

Most CCTV deployments record video but do not understand it. Security teams watch screens, miss events, and react after the fact.

**AIGuard** turns existing cameras into an intelligent security layer that detects people, vehicles, fire, and smoke; enforces restricted zones; and delivers real-time alerts — without replacing the camera estate.

## 2. Business goal

1. Ship a production-quality MVP that runs on **Bharat AI Hub**.
2. Prove value on **4 cameras** with low-latency detection and actionable alerts.
3. Architect modules so **SmartFlow AI, Factory AI, Airport AI, Robotics AI** reuse the same Hub primitives (ingest, vision, tracking, analytics, alerts, auth, tenancy).
4. Scale path: **4 → 100 → 1,000 → 10,000+ cameras** without redesigning domain boundaries.

## 3. Mission

> Transform existing CCTV cameras into intelligent AI-powered security systems.

## 4. Target users & roles

| Role | Who | Primary jobs |
|---|---|---|
| **Admin** | Site / security IT lead | Users, cameras, zones, rules, settings |
| **Operator** | Control-room staff | Live view, acknowledge alerts, investigate |
| **Viewer** | Management / auditor | Read-only dashboard, history, analytics |

RBAC is mandatory for MVP. Multi-site tenancy is designed in schema; MVP may run single-tenant with tenant_id ready.

## 5. Product principles

1. **Hub-first modularity** — AIGuard is an app on Bharat AI Hub, not a monolith that other products fork.
2. **Edge-capable** — inference continues when cloud/control plane is unreachable.
3. **Camera-agnostic** — USB, RTSP, ONVIF (near-term), video files for demo/QA.
4. **Alert-quality over vanity metrics** — fewer false positives beats more detections.
5. **No architecture change without approval** — evolve via ADRs.

## 6. MVP features (Phase 1)

| Feature | Description | Priority |
|---|---|---|
| Person detection | YOLO-based person class with confidence + bbox | P0 |
| Vehicle detection | Vehicle classes (car/truck/bus/motorcycle as model supports) | P0 |
| Fire detection | Fire class / specialized head as configured | P0 |
| Smoke detection | Smoke class as configured | P0 |
| Intrusion detection | Person/vehicle enters restricted zone | P0 |
| Restricted zone | Polygon/rectangle zones per camera | P0 |
| Alert dashboard | Real-time alerts, severity, history | P0 |
| 4-camera support | Concurrent ingest + inference | P0 |
| Live camera status | Online / degraded / offline / reconnecting | P0 |
| JWT + RBAC | Admin / Operator / Viewer | P0 |
| WebSocket streaming | Alert push + camera status events | P0 |
| Video file source | Offline demo / regression | P0 |
| USB + RTSP sources | Production ingest | P0 |

### Explicitly deferred (not MVP)

- Full ONVIF device discovery UI (adapter stub OK)
- Face recognition / biometric ID
- Cloud S3 as primary storage (local first; S3-compatible interface reserved)
- Kubernetes production charts (Docker Compose for MVP)
- SmartFlow / Factory / Airport product UIs
- Mobile native apps
- Multi-tenant self-serve signup

## 7. User stories

### Admin
- As an Admin, I can add an RTSP/USB/file camera so AIGuard can ingest it.
- As an Admin, I can draw a restricted zone on a camera so intrusion rules apply.
- As an Admin, I can create Operator/Viewer users with least privilege.
- As an Admin, I can enable/disable alert rule types (intrusion, fire, smoke, loitering, motion).

### Operator
- As an Operator, I see live camera tiles and connection health.
- As an Operator, I receive real-time alerts when intrusion/fire/smoke occurs.
- As an Operator, I can acknowledge an alert and add a note.
- As an Operator, I can open alert history filtered by camera, type, severity, time.

### Viewer
- As a Viewer, I can see dashboard stats and history without mutating system state.

## 8. Success metrics

| Metric | MVP target | Notes |
|---|---|---|
| Cameras supported | 4 concurrent | Same node |
| End-to-end alert latency | ≤ 2s p95 (event → WS notify) | Excludes camera network RTT extremes |
| Pipeline FPS per camera | ≥ 10 FPS sustained (detect path) | Configurable; quality vs load tradeoff |
| False positive rate (intrusion) | Tracked; baseline in QA | Human-labeled eval set |
| Uptime (edge process) | Auto-reconnect cameras; process supervised by Docker | Restart policy |
| Operator time-to-ack | Measurable in UI | Product KPI |
| Module reuse | Camera/Vision/Tracking/Alert packages importable by Hub apps | Structural success |

## 9. Constraints

| Constraint | Detail |
|---|---|
| Stack | Next.js 15, FastAPI, PostgreSQL, Redis, OpenCV, Ultralytics YOLO, ByteTrack, Docker Compose |
| Storage MVP | Local filesystem; S3-compatible later |
| Auth | JWT + RBAC |
| Architecture | Clean Architecture, Repository pattern, DI, SOLID |
| Scale design | Boundaries must not block 10,000+ cameras later |
| Coding rule | No code before planning approval; no placeholders; no duplicated business logic |

## 10. Out of scope (Phase 1)

Legal/compliance certification, paid SMS gateways, VMS replacement (NVR recording), PTZ control, advanced forensic search, model training UI.

## 11. Risks

| Risk | Mitigation |
|---|---|
| Fire/smoke model quality | Separate eval; tunable confidence; human review path |
| RTSP instability | Reconnect with backoff; health states; frame drop policy |
| GPU absence | CPU YOLO path for MVP demo; document GPU for production |
| Alert storms | Dedupe windows, severity, rate limits |
| Hub coupling too early | Stable ports/adapters; AIGuard owns app domain |

## 12. Approval gate

This PRD is **approved for TRD / schema / implementation planning**.  
**No production code** until Implementation Plan Milestone 0 (repo skeleton) is explicitly approved.
