# AIGuard — Backend Schema

| Field | Value |
|---|---|
| Product | AIGuard |
| Document | Backend Schema v1.0 |
| Database | PostgreSQL 16+ |
| Cache | Redis (sessions, pub/sub, rate limits — not source of truth) |
| Depends on | [01-PRD.md](./01-PRD.md), [02-TRD.md](./02-TRD.md) |

---

## 1. Design principles

1. **Normalized** transactional schema for users, RBAC, cameras, zones, rules, alerts, detections, audit logs.
2. **`tenant_id` on tenant-owned rows** from day one (MVP may use one tenant).
3. **UUIDs** for public IDs; `BIGSERIAL`/`BIGINT` allowed for high-volume detection partitions later.
4. **Soft delete** for cameras/users where history must remain.
5. **Repositories** map 1:1 to aggregates; no business logic in SQL views for MVP.
6. Hot path detections may be time-partitioned in a later milestone without changing API contracts.

## 2. ER diagram

```mermaid
erDiagram
  TENANTS ||--o{ USERS : has
  TENANTS ||--o{ CAMERAS : has
  ROLES ||--o{ USER_ROLES : assigns
  USERS ||--o{ USER_ROLES : has
  PERMISSIONS ||--o{ ROLE_PERMISSIONS : grants
  ROLES ||--o{ ROLE_PERMISSIONS : has
  CAMERAS ||--o{ CAMERA_ZONES : defines
  CAMERAS ||--o{ ALERT_RULES : configures
  CAMERAS ||--o{ DETECTIONS : produces
  CAMERAS ||--o{ EVENTS : produces
  CAMERAS ||--o{ ALERTS : raises
  ALERT_RULES ||--o{ ALERTS : triggers
  USERS ||--o{ ALERTS : acknowledges
  USERS ||--o{ AUDIT_LOGS : acts
  ALERTS ||--o{ ALERT_EVENTS : links
  EVENTS ||--o{ ALERT_EVENTS : links

  TENANTS {
    uuid id PK
    string name
    string slug UK
    string status
    timestamptz created_at
  }

  USERS {
    uuid id PK
    uuid tenant_id FK
    string email UK
    string password_hash
    string full_name
    string status
    timestamptz last_login_at
    timestamptz created_at
    timestamptz deleted_at
  }

  ROLES {
    uuid id PK
    string code UK
    string name
  }

  PERMISSIONS {
    uuid id PK
    string code UK
    string description
  }

  USER_ROLES {
    uuid user_id FK
    uuid role_id FK
  }

  ROLE_PERMISSIONS {
    uuid role_id FK
    uuid permission_id FK
  }

  CAMERAS {
    uuid id PK
    uuid tenant_id FK
    string name
    string source_type
    text source_uri
    text credentials_encrypted
    string status
    boolean enabled
    jsonb config
    timestamptz last_frame_at
    timestamptz created_at
    timestamptz deleted_at
  }

  CAMERA_ZONES {
    uuid id PK
    uuid camera_id FK
    string name
    string zone_type
    jsonb polygon
    boolean enabled
  }

  ALERT_RULES {
    uuid id PK
    uuid camera_id FK
    string rule_type
    string severity
    jsonb params
    boolean enabled
  }

  DETECTIONS {
    bigint id PK
    uuid tenant_id FK
    uuid camera_id FK
    timestamptz ts
    string class_name
    float confidence
    int track_id
    jsonb bbox
    uuid frame_ref
  }

  EVENTS {
    uuid id PK
    uuid tenant_id FK
    uuid camera_id FK
    string event_type
    string severity
    jsonb payload
    timestamptz ts
  }

  ALERTS {
    uuid id PK
    uuid tenant_id FK
    uuid camera_id FK
    uuid rule_id FK
    string alert_type
    string severity
    string status
    jsonb payload
    text snapshot_path
    uuid acknowledged_by FK
    timestamptz acknowledged_at
    text ack_note
    timestamptz created_at
    timestamptz updated_at
  }

  ALERT_EVENTS {
    uuid alert_id FK
    uuid event_id FK
  }

  AUDIT_LOGS {
    uuid id PK
    uuid tenant_id FK
    uuid actor_user_id FK
    string action
    string resource_type
    uuid resource_id
    jsonb metadata
    inet ip
    timestamptz created_at
  }

  SYSTEM_LOGS {
    uuid id PK
    uuid tenant_id FK
    string module
    string level
    string message
    jsonb context
    float latency_ms
    timestamptz created_at
  }
```

## 3. Table dictionary

### 3.1 `tenants`
Multi-product Hub readiness. MVP seeds `tenant_id` for Bharat.ai default site.

### 3.2 `users`
Auth identity. `status`: `active|disabled`. Unique `(tenant_id, email)`.

### 3.3 `roles` / `permissions` / maps
Seed roles: `admin`, `operator`, `viewer`.  
Permissions examples: `camera:write`, `alert:ack`, `user:write`, `settings:write`, `*:read`.

### 3.4 `cameras`
| Column | Notes |
|---|---|
| `source_type` | `usb\|rtsp\|file\|onvif` |
| `source_uri` | device index, RTSP URL, or file path |
| `credentials_encrypted` | nullable; never store plaintext |
| `status` | `online\|reconnecting\|offline\|degraded` |
| `config` | fps target, resolution hints, model overrides |

### 3.5 `camera_zones`
`zone_type`: `restricted` (MVP), future `loiter`, `counting`.  
`polygon`: GeoJSON-like list of normalized `[x,y]` in 0–1 frame space.

### 3.6 `alert_rules`
`rule_type`: `intrusion|fire|smoke|loitering|motion`.  
`params`: thresholds, duration_sec, classes[].

### 3.7 `detections`
High volume. Index by `(camera_id, ts DESC)`. Retain shorter than alerts. Optional partition by day later.

### 3.8 `events`
Domain events (detection bursts, zone enter/exit, system). Alerts reference events via `alert_events`.

### 3.9 `alerts`
`status`: `open|acknowledged|resolved|suppressed`.  
`payload`: track_id, zone_id, confidences, counts.  
`snapshot_path`: local relative path (S3 key later).

### 3.10 `audit_logs`
Security-relevant mutations and login outcomes.

### 3.11 `system_logs`
Optional DB sink; primary logs go to stdout JSON. Use for MVP admin “recent errors” if needed — can be file-only initially.

## 4. Relationships summary

- Tenant 1—* Users, Cameras, Alerts, Events, Detections  
- Camera 1—* Zones, Rules, Detections, Events, Alerts  
- User *—* Roles *—* Permissions  
- Alert *—* Events (evidence link)  
- User 0—1 acknowledges Alert  

## 5. Indexes

```sql
-- tenants
CREATE UNIQUE INDEX ux_tenants_slug ON tenants(slug);

-- users
CREATE UNIQUE INDEX ux_users_tenant_email ON users(tenant_id, email) WHERE deleted_at IS NULL;
CREATE INDEX ix_users_tenant ON users(tenant_id);

-- cameras
CREATE INDEX ix_cameras_tenant ON cameras(tenant_id) WHERE deleted_at IS NULL;
CREATE INDEX ix_cameras_status ON cameras(tenant_id, status);

-- zones / rules
CREATE INDEX ix_zones_camera ON camera_zones(camera_id);
CREATE INDEX ix_rules_camera ON alert_rules(camera_id, enabled);

-- detections (hot)
CREATE INDEX ix_detections_camera_ts ON detections(camera_id, ts DESC);
CREATE INDEX ix_detections_tenant_ts ON detections(tenant_id, ts DESC);

-- events / alerts
CREATE INDEX ix_events_camera_ts ON events(camera_id, ts DESC);
CREATE INDEX ix_alerts_tenant_created ON alerts(tenant_id, created_at DESC);
CREATE INDEX ix_alerts_status ON alerts(tenant_id, status, severity);
CREATE INDEX ix_alerts_camera ON alerts(camera_id, created_at DESC);

-- audit
CREATE INDEX ix_audit_tenant_created ON audit_logs(tenant_id, created_at DESC);
```

## 6. Partitioning strategy

| Phase | Strategy |
|---|---|
| MVP (4 cams) | No partitions |
| 100 cams | Partition `detections` / `events` by month (`RANGE ts`) |
| 1000+ | Partition by day + archive cold partitions to object storage |

Alerts stay unpartitioned longer (lower volume, high query value).

## 7. Naming conventions

| Object | Convention |
|---|---|
| Tables | `snake_case` plural |
| Columns | `snake_case` |
| PK | `id` |
| FK | `{table_singular}_id` |
| Timestamps | `*_at` timestamptz UTC |
| Booleans | `is_*` or clear adjectives (`enabled`) |
| Enums | DB check constraints or PG enums — prefer text + check for evolvability |

## 8. Security rules (data layer)

1. Every tenant-owned query **must** include `tenant_id` (enforced in repositories).
2. Password only as `password_hash`.
3. Camera credentials encrypted with application key; decrypt only in edge/config service memory.
4. Viewers: no `UPDATE` on alerts except none; Operators: ack fields only; Admins: full.
5. Soft-deleted cameras excluded from default lists; retained for historical alert joins.

## 9. Redis usage (non-authoritative)

| Key pattern | Purpose |
|---|---|
| `session:{token}` | Optional session store |
| `ratelimit:{user}:{route}` | API throttling |
| `pubsub:tenant:{id}` | WS fanout |
| `camera:status:{id}` | Hot status cache |
| `alert:dedupe:{hash}` | Dedupe window |

## 10. Backup & migration

| Concern | MVP plan |
|---|---|
| Migrations | Alembic (API service owns migrations) |
| Backup | Nightly `pg_dump` of Compose volume; retain 7–14 days |
| Clips | Filesystem volume; backup separate from DB |
| Restore drill | Documented in Deployment Guide (later) |

## 11. Seed data (MVP)

- 1 tenant: `bharat-ai`
- Roles + permissions matrix
- 1 Admin user (password from env on first boot)
- Optional demo file cameras (disabled by default)

## 12. Approval gate

Schema changes that break Hub reuse (`tenant_id`, camera source ports, alert status machine) require architecture approval.
