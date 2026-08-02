"""API schemas for auth."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1)


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    roles: list[str]


class MeResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    email: str
    full_name: str
    status: str
    roles: list[str]
    permissions: list[str]
    last_login_at: datetime | None
