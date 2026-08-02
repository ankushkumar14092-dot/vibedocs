from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True, slots=True)
class User:
    id: UUID
    tenant_id: UUID
    email: str
    password_hash: str
    full_name: str
    status: str
    role_codes: tuple[str, ...]
    permission_codes: tuple[str, ...]
    last_login_at: datetime | None
    created_at: datetime
    deleted_at: datetime | None = None

    @property
    def is_active(self) -> bool:
        return self.status == "active" and self.deleted_at is None
