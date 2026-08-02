# AIGuard — UI/UX Brief

| Field | Value |
|---|---|
| Product | AIGuard |
| Company | Bharat.ai |
| Document | UI/UX Brief v1.1 |
| Status | Design contract — senior / premium / anti–vibe-code |
| Depends on | [03-APP-FLOW.md](./03-APP-FLOW.md) |

---

## 0. Design mandate (non-negotiable)

AIGuard must feel like it was designed by a **senior product designer** for a real security operations product — **simple, premium, calm, confident**.

It must **not** feel:

- Made by AI
- “Vibe coded” / template dashboard
- Startup landing-page energy inside the app
- Over-decorated “futuristic SOC”

**North star:** Linear / Stripe Dashboard / Bloomberg terminal restraint — applied to CCTV security. Fewer elements. More craft.

---

## 1. Design vibe

**Quiet premium command center.**

- One clear job per screen.
- Lots of intentional negative space; no cluttered widget walls.
- Typography and spacing do the hierarchy — not gradients, glows, or badges.
- Color is mostly neutral; status color appears only when it means something.
- Every control looks deliberate; nothing “extra for polish.”

**Brand:** **AIGuard** is the product name. **Bharat.ai** is quiet secondary. Never let a marketing headline overpower the shell.

---

## 2. Anti-patterns (hard ban)

These make UI look AI-generated or vibe-coded. **Do not ship any of them.**

| Ban | Why it looks fake |
|---|---|
| Purple / indigo glow themes | Default AI aesthetic |
| Neon gradients, glassmorphism, mesh backgrounds | Decoration, not tools |
| Multi-layer drop shadows, colored glows on cards | Cheap depth |
| Pill clusters, stat strips, icon rows in the header | Dashboard spam |
| Emoji as UI icons | Amateur |
| Rounded-full “chip soup” everywhere | Template look |
| Giant display headlines + vague copy (“Unlock intelligence”) | Landing page, not SOC |
| Bento / collage of 8+ equal cards on first view | No hierarchy |
| Animated gradient borders, shine sweeps | Novelty |
| Inter / Roboto / Arial as brand stack | Generic AI default |
| Dark mode + purple accent as the whole identity | Cliché |
| Cream + terracotta + serif “editorial” kit | Wrong product |
| Decorative charts with no operator job | Vanity metrics |

**If removing a border, shadow, radius, or badge does not hurt understanding — remove it.**

---

## 3. Senior designer principles

1. **Restraint over decoration** — one accent color, used rarely.
2. **Hierarchy over density** — primary action and critical alert win the eye first.
3. **Consistency over novelty** — same spacing scale, same button sizes, same table patterns.
4. **Craft in the details** — alignment, 4px grid, optical balance, empty states that feel considered.
5. **Content is the UI** — real camera names, real times, real severities; no lorem or fake “AI insights” blurbs.
6. **Quiet chrome** — sidebar and top bar recede; data and video come forward.
7. **Premium = materials + type + space** — not effects.

---

## 4. Visual direction

| Element | Direction |
|---|---|
| Surfaces | Flat graphite panels; separation via **1px hairline borders**, not shadows |
| Depth | Almost none; elevate only modals/dropdowns with a single soft border |
| Radius | **6–8px** controls; **0–4px** for dense tables/video frames (not bubbly) |
| Accent | One cool blue for focus/primary — never a purple theme |
| Status | Small dots + text labels; never rainbow badges |
| Icons | Stroke icons only (Lucide), 16–20px, one weight; no duotone flash |

---

## 5. Color palette

### Dark mode (MVP default)

| Token | Hex | Usage |
|---|---|---|
| `bg.app` | `#0C0E11` | App canvas |
| `bg.panel` | `#12151A` | Sidebar / panels |
| `bg.elevated` | `#181C22` | Menus, popovers |
| `bg.hover` | `#1C2129` | Row / nav hover |
| `border.subtle` | `#262B33` | Dividers, inputs |
| `border.strong` | `#3A4150` | Focused containers |
| `text.primary` | `#F2F4F7` | Primary text |
| `text.secondary` | `#9AA3B2` | Meta, labels |
| `text.muted` | `#6B7380` | Placeholders, hints |
| `accent.brand` | `#3B82F6` | Primary button, links, focus ring |
| `accent.brandHover` | `#2563EB` | Hover |
| `status.online` | `#22A06B` | Online / success |
| `status.warn` | `#D0920E` | Reconnecting / medium |
| `status.critical` | `#E5484D` | Critical / offline / fire |
| `status.info` | `#5B9BD5` | Low / info |

### Light mode (secondary)

| Token | Hex | Usage |
|---|---|---|
| `bg.app` | `#F5F6F8` | Canvas |
| `bg.panel` | `#FFFFFF` | Panels |
| `border.subtle` | `#E2E5EB` | Dividers |
| `text.primary` | `#12151A` | Body |
| `text.secondary` | `#5C6570` | Meta |
| `accent.brand` | `#2563EB` | Primary |

No gradient fills. No colored page backgrounds. Status hues appear **only** on status UI.

Implement as CSS variables `--ag-*` → Tailwind theme.

---

## 6. Typography

| Role | Family | Spec |
|---|---|---|
| UI + brand | **Geist** or **IBM Plex Sans** | Pick one; use everywhere |
| Mono | **Geist Mono** or **IBM Plex Mono** | IDs, timestamps, FPS |

**Rules**
- Base **14px / 20px** line-height for body.
- Scale only: 12 · 13 · 14 · 16 · 18 · 24.
- Login wordmark ≤ **28px**, not a poster.
- No ultra-light (100/200) weights — they feel trendy/AI.
- Prefer **medium (500)** for labels, **semibold (600)** for titles — sparingly.
- Letter-spacing: default; never display tracking gimmicks.

---

## 7. Spacing & layout

- **4px grid.** Allowed: 4, 8, 12, 16, 24, 32, 48.
- Sidebar **220–240px**, collapsible to icon rail **56–64px**.
- Page padding **24px** desktop; **16px** mobile.
- Forms max **560–640px** — not full-bleed sprawl.
- Dashboard: **one primary region** (camera grid or alert focus) + one secondary rail — not six equal cards.
- Camera grid for 4 cams: clean **2×2**, equal gutters, no fancy masonry.
- Tables: comfortable row height (~40–44px); align numbers/timestamps consistently.

---

## 8. Components (shadcn, heavily restrained)

Use shadcn as **structure**, then strip default “cardy” look until it feels custom.

| Component | Senior treatment |
|---|---|
| Button | Solid primary (brand), quiet ghost secondary; height 36px; no shiny gradients |
| Input | Hairline border, subtle fill; clear focus ring; no thick glow |
| Table | Flat; row hover only; no zebra noise unless needed for scan |
| Badge | Rare; text + small status dot preferred |
| Dialog | Narrow, calm; title + body + 1–2 actions |
| Toast | Minimal; critical = left severity bar, not bouncing |
| Card | **Default off.** Use only when the block is an interaction surface |
| Nav item | Text + icon; active = quiet fill, not neon pill |
| Empty state | One sentence + one action; no illustration soup |

Custom: `LiveTile`, `AlertRow`, `ZoneCanvas`, `StatusDot`.

---

## 9. Screen craft notes

### Login
- Centered, narrow form. Wordmark **AIGuard**. Line under: Bharat.ai.
- No hero illustration, no abstract AI art, no fake video wall.
- One primary CTA: Sign in.

### Dashboard
- First glance: camera health + open critical alerts.
- No “Welcome back, here’s your AI summary” cards.
- Live feed / tiles dominate; stats are small and few (≤3).

### Cameras / Alerts / History
- Table-first. Filters as a single quiet toolbar.
- Severity as left edge bar or StatusDot + label — not colorful pill piles.

### Settings
- Grouped sections, short labels, helper text in muted tone.
- Looks like Linear Settings — not a marketing site.

---

## 10. Motion

- Duration **120–200ms**, ease-out. Almost invisible.
- Allowed: alert row enter, toast, reconnect pulse (opacity only).
- **Forbidden:** parallax, page wipe, gradient animation, skeleton shimmer extravaganzas, micro-bounce on every hover.

Premium motion is something you barely notice.

---

## 11. Content & tone

- Operational, short, human: “Camera 3 offline — reconnecting.”
- No hype: avoid “intelligent,” “next-gen,” “powered by AI” in the chrome.
- Error copy is specific and calm.
- Confirm destructive actions once, clearly.

---

## 12. Accessibility

- WCAG AA contrast.
- Severity = **color + label + shape** (dot/bar).
- Visible focus rings (`accent.brand`).
- Keyboard: ack, traverse lists, close dialogs.

---

## 13. Design QA checklist (before any UI merge)

- [ ] Would a senior designer at a fintech/SOC product ship this?
- [ ] Does it still work in grayscale? (hierarchy holds)
- [ ] Can I remove 30% of UI chrome without losing meaning?
- [ ] Zero purple glow / gradient mesh / emoji / pill spam?
- [ ] One accent color only?
- [ ] Login and Dashboard feel like the same product family?
- [ ] Nothing looks like a default shadcn demo page?

If any check fails → redesign, don’t “add more polish.”

---

## 14. Approval gate

This brief is the **UI contract** for `apps/web`.  
Implementation must follow **simple premium senior craft**. Aesthetic deviations (especially AI/vibe look) require product + design approval.
