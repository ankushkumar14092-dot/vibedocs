# AIGuard — App Flow

| Field | Value |
|---|---|
| Product | AIGuard |
| Document | App Flow v1.0 |
| Depends on | [01-PRD.md](./01-PRD.md), [02-TRD.md](./02-TRD.md) |

---

## 1. Screen inventory (MVP)

| Route | Page | Roles | Purpose |
|---|---|---|---|
| `/login` | Login | public | Authenticate |
| `/` | Dashboard | all authenticated | Live summary + alert feed |
| `/cameras` | Cameras | all; mutate Admin | List, status, add/edit (Admin) |
| `/cameras/[id]` | Camera detail | all; zones Admin | Live tile, zones, rules |
| `/alerts` | Alerts | all; ack Admin/Operator | Active + filterable feed |
| `/alerts/[id]` | Alert detail | all; ack Admin/Operator | Evidence, timeline, ack |
| `/history` | History | all | Past alerts/events |
| `/analytics` | Analytics | all | Counts, occupancy, trends |
| `/settings` | Settings | Admin (others read-limited) | Users, thresholds, retention |
| `/unauthorized` | 403 | authenticated | Role blocked |
| `/offline` | Degraded banner | all | Edge/API unreachable messaging |

## 2. Primary navigation map

```
Login
  └─ Dashboard ─────────────────────────────┐
       ├─ Cameras ── Camera detail ─────────┤
       ├─ Alerts ─── Alert detail ──────────┤  (global nav)
       ├─ History ──────────────────────────┤
       ├─ Analytics ────────────────────────┤
       └─ Settings (Admin) ─────────────────┘
```

**Nav rules**
- Persistent left nav (desktop); bottom or drawer (mobile).
- Alert badge count on **Alerts** + top bar critical toast for `critical` severity.
- Role-hidden actions (not merely disabled without explanation).

## 3. Key user journeys

### 3.1 Login

```
Enter email/username + password
  → Validate client-side non-empty
  → POST /api/v1/auth/login
  → Success: store session, redirect to Dashboard (or ?next=)
  → Failure: inline error, no user enumeration beyond generic message
  → Locked/disabled account: specific safe message
```

### 3.2 Operator — intrusion alert

```
Dashboard/Alerts connected to WS
  → Edge detects person in restricted zone
  → AlertEngine emits alert
  → WS event alert.created
  → UI: toast + feed row + camera highlight
  → Operator opens Alert detail
  → Views snapshot/clip + zone overlay metadata
  → Acknowledge + optional note
  → POST /api/v1/alerts/{id}/ack
  → State: open → acknowledged
```

### 3.3 Admin — add RTSP camera

```
Cameras → Add Camera
  → Form: name, source_type=rtsp, url, credentials, enabled
  → POST /api/v1/cameras
  → Edge picks up config (poll or control message)
  → Status: reconnecting → online | offline
  → Admin draws restricted zone on Camera detail
  → PUT zones; rules enabled
```

### 3.4 Admin — fire/smoke readiness

```
Settings → Detection thresholds
  → Set fire/smoke confidence
  → Save
  → Edge reloads config
  → Test with file camera fixture (Settings or Cameras lab)
```

### 3.5 Viewer — analytics only

```
Login as Viewer
  → Dashboard read-only
  → Analytics charts
  → Attempt Settings mutate → 403 / unauthorized page
```

### 3.6 Offline / reconnect

```
API or Edge WS drops
  → Client shows degraded banner
  → Retry WS with backoff
  → On restore: resync alert cursor / snapshot query
  → Edge offline from cloud: local inference continues; sync queue drains later
```

## 4. Screen-level flows

### Dashboard
- Widgets: cameras online/total, open alerts, people/vehicle counts (last window), critical feed.
- Click camera tile → Camera detail.
- Click alert → Alert detail.

### Cameras
- Table/cards: name, source, status, FPS, last frame age.
- Admin: Add / Edit / Enable-Disable / Delete (soft).
- Edge cases: invalid RTSP → status offline + error reason; USB busy → degraded.

### Camera detail
- Preview (thumbnail stream or last frame).
- Zone editor (Admin): polygon points, label `restricted`.
- Rule toggles per camera.
- Recent detections summary.

### Alerts
- Filters: severity, type, camera, status, time range.
- Live insert at top when WS event arrives.
- Bulk ack (Operator/Admin) — MVP optional; single ack required.

### History
- Same filters; no live insert required (poll or manual refresh).
- Export CSV — deferred unless trivial.

### Analytics
- People/vehicle counts over time.
- Alerts by type.
- Occupancy per zone (if zone analytics enabled).
- Empty state when no data in range.

### Settings
- Users CRUD (Admin).
- Global thresholds.
- Retention days for clips/events.
- System info (version, model versions).

## 5. Edge / error states

| State | UI behavior |
|---|---|
| Invalid credentials | Login error |
| Session expired | Redirect login + toast |
| 403 | Unauthorized page |
| Camera offline | Red status; disable live expectations |
| Camera reconnecting | Amber pulse status |
| No cameras configured | Empty state CTA for Admin |
| WS disconnected | Banner; queue local UI notifications if any |
| Alert ack conflict (already ack) | Idempotent success or info toast |
| Model load failure (edge) | System health critical; Admin settings flag |
| Storage full | Stop clip write; alert `system.storage_full`; keep metadata |
| Slow inference | Degraded FPS badge on camera |

## 6. WebSocket event map (UI)

| Event | UI effect |
|---|---|
| `camera.status` | Update status chip |
| `alert.created` | Feed + toast if severity ≥ threshold |
| `alert.updated` | Update row |
| `stats.tick` | Dashboard counters |
| `system.health` | Global health indicator |

## 7. Permission matrix (UI)

| Action | Admin | Operator | Viewer |
|---|---|---|---|
| View dashboard | ✓ | ✓ | ✓ |
| Ack alerts | ✓ | ✓ | ✗ |
| Manage cameras | ✓ | ✗ | ✗ |
| Edit zones/rules | ✓ | ✗ | ✗ |
| Manage users | ✓ | ✗ | ✗ |
| Change thresholds | ✓ | ✗ | ✗ |

## 8. Approval gate

App Flow is the contract for UI routes and journeys. Route additions require PRD/TRD sync.
