from __future__ import annotations

from typing import Any, Protocol
from uuid import UUID


class AuditLogRepository(Protocol):
    async def record(
        self,
        *,
        tenant_id: UUID | None,
        actor_user_id: UUID | None,
        action: str,
        resource_type: str,
        resource_id: UUID | None = None,
        metadata: dict[str, Any] | None = None,
        ip: str | None = None,
    ) -> None: ...
