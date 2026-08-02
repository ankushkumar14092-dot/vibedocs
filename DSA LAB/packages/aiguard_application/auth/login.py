from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from aiguard_application.auth.audit_actions import LOGIN_FAILED, LOGIN_SUCCESS
from aiguard_application.auth.password import verify_password
from aiguard_application.auth.tokens import TokenService
from aiguard_domain.entities.user import User
from aiguard_domain.ports.audit import AuditLogRepository
from aiguard_domain.ports.user_repository import UserRepository
from aiguard_domain.value_objects.email import Email
from aiguard_shared.errors import UnauthorizedError


@dataclass(frozen=True, slots=True)
class LoginResult:
    access_token: str
    token_type: str
    user: User


class LoginUseCase:
    def __init__(
        self,
        users: UserRepository,
        tokens: TokenService,
        audit: AuditLogRepository,
        *,
        default_tenant_id: UUID,
    ) -> None:
        self._users = users
        self._tokens = tokens
        self._audit = audit
        self._tenant_id = default_tenant_id

    async def execute(
        self,
        email: str,
        password: str,
        *,
        ip: str | None = None,
    ) -> LoginResult:
        try:
            normalized = Email(email).value
        except ValueError as exc:
            raise UnauthorizedError("Invalid credentials") from exc

        user = await self._users.get_by_email(self._tenant_id, normalized)
        if user is None or not user.is_active or not verify_password(user.password_hash, password):
            await self._audit.record(
                tenant_id=self._tenant_id,
                actor_user_id=None,
                action=LOGIN_FAILED,
                resource_type="user",
                metadata={"email": normalized},
                ip=ip,
            )
            raise UnauthorizedError("Invalid credentials")

        token = self._tokens.issue(
            user_id=user.id,
            tenant_id=user.tenant_id,
            roles=user.role_codes,
        )
        await self._users.update_last_login(user.tenant_id, user.id)
        await self._audit.record(
            tenant_id=user.tenant_id,
            actor_user_id=user.id,
            action=LOGIN_SUCCESS,
            resource_type="user",
            resource_id=user.id,
            ip=ip,
        )
        return LoginResult(access_token=token, token_type="bearer", user=user)
