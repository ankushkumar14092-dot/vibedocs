# AIGuard — High-Level Design (HLD)

| Field | Value |
|---|---|
| Product | AIGuard |
| Company | Bharat.ai |
| Platform | Bharat AI Hub (first application) |
| Document | HLD v1.0 |
| Status | Draft — awaiting architecture approval |
| Depends on | [01-PRD.md](./01-PRD.md), [02-TRD.md](./02-TRD.md) |
| Companion | [08-LLD.md](./08-LLD.md) |

---

## 1. Purpose

This HLD defines **system boundaries, planes, major components, deployment topology, and scale model** for AIGuard. It does not define class-level APIs (see LLD).

**Rule:** Never change this architecture without approval.

---

## 2. System context

```mermaid
flowchart LR
  Ops["Operators / Admins / Viewers"]
  Cams["CCTV Estate<br/>USB · RTSP · File · ONVIF later"]
  AG["AIGuard<br/>Bharat.ai"]
  Hub["Bharat AI Hub<br/>shared kernel"]
  Future["Future apps<br/>SmartFlow · Factory · Airport · Robotics"]
  Notify["Notify channels<br/>email/SMS/webhook — later"]

  Ops -->|HTTPS / WSS| AG
  Cams -->|Video| AG
  AG --> Hub
  Hub -.-> Future
  AG -.-> Notify
```

| Actor / system | Relationship |
|---|---|
| Security operators | Live view, ack alerts |
| Admins | Cameras, zones, users, thresholds |
| Viewers | Read-only analytics/history |
| Camera estate | Ingest sources |
| Bharat AI Hub | Shared ingest/vision/track/alert bus primitives |
| SmartFlow / others | Reuse Hub modules; not forks of AIGuard UI |

---

## 3. Architecture pattern (approved stance pending sign-off)

**Modular monolith control plane + edge AI worker(s)**

| Option | Decision | Why |
|---|---|---|
| Microservices everywhere | Rejected (MVP) | Ops cost before PMF |
| Serverless inference | Rejected | Long-lived RTSP + continuous GPU/CPU |
| Single process monolith | Rejected | Blocks offline edge + Hub reuse |
| **Modular monolith CP + edge worker** | **Selected** | Clear modules, two deployables, extract later |

---

## 4. High-level component diagram

```mermaid
flowchart TB
  subgraph Clients
    WEB["Next.js Dashboard"]
  end

  subgraph EdgePlane["Edge Plane — per site / node"]
    CM["Camera Manager"]
    FQ["Frame Queue"]
    PIPE["AI Pipeline<br/>Vision → Track → Analytics → Decision → Alert"]
    LOCAL[("Local store<br/>clips + offline queue")]
    EWS["Edge events / optional LAN WS"]
  end

  subgraph ControlPlane["Control Plane — Hub-ready"]
    GW["API Gateway<br/>REST + WebSocket"]
    AUTH["Auth + RBAC"]
    CORE["Core services<br/>Cameras · Zones · Rules · Alerts · Media · Users"]
    BUS["Event bus / Redis pub-sub"]
    PG[("PostgreSQL")]
    RD[("Redis")]
    FS[("Local object storage<br/>→ S3 later")]
  end

  WEB --> GW
  Cams2["Cameras"] --> CM
  CM --> FQ --> PIPE
  PIPE --> LOCAL
  PIPE --> BUS
  PIPE --> EWS
  GW --> AUTH --> CORE
  CORE --> PG
  CORE --> FS
  BUS --> CORE
  GW --> RD
  AUTH --> RD
```

---

## 5. Logical tiers

| Tier | Components | Responsibility |
|---|---|---|
| Presentation | Next.js 15 + shadcn | Screens, WS client, RBAC-aware UI |
| Application (CP) | FastAPI BFF / use cases | Auth, CRUD, alert ack, stats |
| Intelligence (Edge) | Vision, Track, Analytics, Decision, Alert | Real-time understanding |
| Data | Postgres, Redis, local FS | Truth, cache/fanout, clips |
| Platform | Docker Compose → K8s later | Packaging & ops |

---

## 6. Deployables

| Deployable | Image | Role |
|---|---|---|
| `web` | Next.js | Dashboard |
| `api` | FastAPI | Control plane |
| `edge_worker` | Python CV stack | Ingest + inference + rules |
| `postgres` | Official | System of record |
| `redis` | Official | Cache, rate limit, pub/sub |

MVP: all via **Docker Compose**. Future: same images on **Kubernetes** (CP in cluster; edge workers at sites).

---

## 7. Data flow (HLD)

```mermaid
sequenceDiagram
  participant C as Camera
  participant E as Edge Worker
  participant B as Bus / API
  participant DB as Postgres
  participant UI as Dashboard

  C->>E: Frames
  E->>E: Detect → Track → Decide
  E->>B: Alert / status events
  B->>DB: Persist alert
  B->>UI: WebSocket push
  UI->>B: Ack / queries
  B->>DB: Update / read
```

**Online:** edge publishes to control plane; UI fans out via WS.  
**Offline:** edge continues inference + local queue; sync when link returns.

---

## 8. Scale model (no redesign)

```mermaid
flowchart LR
  V1["v1: 4 cams<br/>1 edge + 1 CP"] --> V2["v2: ~100 cams<br/>N edge shards"]
  V2 --> V3["v3: 1k–10k+ cams<br/>many sites · K8s CP<br/>partitioned events"]
```

| Scale | Strategy |
|---|---|
| 4 | Single edge node, in-process pipeline |
| 100 | Shard cameras across edge nodes; CP HA |
| 1,000–10,000+ | Site-local edge fleets; partitioned bus; DB partitions for detections |

**Scale unit = edge node owning N cameras.** Control plane stays horizontally scalable and stateless (session/fanout in Redis).

---

## 9. Cross-cutting concerns (HLD)

| Concern | Approach |
|---|---|
| Security | JWT + RBAC; encrypted camera secrets; audit logs |
| Observability | Structured JSON logs (error/warn/perf/latency) per module |
| Multi-tenant | `tenant_id` on all tenant rows (Hub-ready) |
| Storage | Local FS MVP; S3-compatible port later |
| Hub reuse | Shared kernel ports; AIGuard-specific rules stay in app |

---

## 10. Future product reuse

| Product | Reuses | Replaces / extends |
|---|---|---|
| SmartFlow AI | Camera, Vision, Track, Bus, Auth | Workflow decision layer |
| Factory AI | Same + zone analytics | Industrial rule packs |
| Airport AI | Same + multi-site tenancy | Aviation policies |
| Robotics AI | Vision/Track ports | Robot-specific actuators |

---

## 11. Architecture Decision Records (summary)

| ADR | Decision | Why |
|---|---|---|
| ADR-001 | Modular monolith CP + edge worker | Offline + Hub split without microservice tax |
| ADR-002 | Postgres system of record | Relational integrity for RBAC/alerts |
| ADR-003 | Redis pub/sub for WS fanout | Simple MVP realtime; Kafka later if needed |
| ADR-004 | YOLO + ByteTrack | Proven detect/track baseline for MVP |
| ADR-005 | Docker Compose first | Ship pilot; K8s without rewrite |

Full ADR text lives with engineering; changing any ADR needs approval.

---

## 12. Out of scope for HLD

Class diagrams, method signatures, SQL DDL detail → **[08-LLD.md](./08-LLD.md)** and **[05-BACKEND-SCHEMA.md](./05-BACKEND-SCHEMA.md)**.

---

## 13. Approval gate

| Role | Decision |
|---|---|
| Architecture / CTO | Approve / Changes |
| Product | Approve / Changes |

No implementation that violates this HLD without a new approved ADR.
