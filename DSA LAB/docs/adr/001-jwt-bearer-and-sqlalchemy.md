# ADR-001: JWT Bearer + SQLAlchemy 2 async

| Field | Value |
|-------|-------|
| Status | Accepted |
| Date | 2026-08-02 |
| Milestone | M1 |
| Deciders | Eng (Implementation Plan locked decisions) |

## Context

TRD left open: JWT storage (cookie vs bearer) and ORM (SQLAlchemy vs raw asyncpg).

## Decision

1. **JWT delivery:** Bearer access token in `Authorization: Bearer <token>`.
2. **ORM:** SQLAlchemy 2.0 async + asyncpg + Alembic.
3. **Password hashing:** argon2 (`argon2-cffi`).
4. **JWT claims (M1 polish):** `iss=aiguard-api`, `aud=aiguard-web`, unique `jti`, `nbf`/`iat`/`exp`.
5. **Audit actions:** `LOGIN_SUCCESS` / `LOGIN_FAILED` (refresh/logout later).
6. **Permissions:** returned sorted alphabetically for deterministic clients/tests.

## Consequences

- Web (M6) stores token in memory (or later httpOnly cookie without changing claims).
- Repositories use async sessions; every tenant-owned query filters `tenant_id`.
- Cookie/session store can be added later behind the same JWT claims contract.
