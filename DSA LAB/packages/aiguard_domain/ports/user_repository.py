from __future__ import annotations

from typing import Protocol
from uuid import UUID

from aiguard_domain.entities.user import User


class UserRepository(Protocol):
    async def get_by_email(self, tenant_id: UUID, email: str) -> User | None: ...

    async def get_by_id(self, tenant_id: UUID, user_id: UUID) -> User | None: ...

    async def update_last_login(self, tenant_id: UUID, user_id: UUID) -> None: ...
