from __future__ import annotations

from uuid import UUID

from aiguard_domain.entities.user import User
from aiguard_domain.ports.user_repository import UserRepository
from aiguard_shared.errors import UnauthorizedError


class GetMeUseCase:
    def __init__(self, users: UserRepository) -> None:
        self._users = users

    async def execute(self, tenant_id: UUID, user_id: UUID) -> User:
        user = await self._users.get_by_id(tenant_id, user_id)
        if user is None or not user.is_active:
            raise UnauthorizedError("User not found or inactive")
        return user
