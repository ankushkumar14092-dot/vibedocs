"""FastAPI composition root / DI."""

from __future__ import annotations

from collections.abc import AsyncIterator
from dataclasses import dataclass
from typing import Annotated
from uuid import UUID

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from aiguard_application.auth import GetMeUseCase, LoginUseCase, TokenService
from aiguard_domain.entities.user import User
from aiguard_domain.rules import RbacPolicy
from aiguard_infrastructure.persistence.audit_repository import SqlAlchemyAuditLogRepository
from aiguard_infrastructure.persistence.db import get_session_factory
from aiguard_infrastructure.persistence.models import TenantRow
from aiguard_infrastructure.persistence.user_repository import SqlAlchemyUserRepository
from aiguard_shared.config import Settings, get_settings
from aiguard_shared.errors import ForbiddenError, UnauthorizedError

_bearer = HTTPBearer(auto_error=False)


@dataclass(slots=True)
class CurrentUser:
    user: User
    tenant_id: UUID


async def get_db_session() -> AsyncIterator[AsyncSession]:
    factory = get_session_factory()
    async with factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def get_default_tenant_id(
    session: Annotated[AsyncSession, Depends(get_db_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> UUID:
    stmt = select(TenantRow).where(TenantRow.slug == settings.default_tenant_slug)
    tenant = (await session.execute(stmt)).scalar_one_or_none()
    if tenant is None:
        raise UnauthorizedError("Tenant not bootstrapped")
    return tenant.id


def get_token_service(settings: Annotated[Settings, Depends(get_settings)]) -> TokenService:
    return TokenService(
        secret=settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
        expire_minutes=settings.jwt_expire_minutes,
        issuer=settings.jwt_issuer,
        audience=settings.jwt_audience,
    )


def get_rbac_policy() -> RbacPolicy:
    return RbacPolicy()


async def get_login_use_case(
    session: Annotated[AsyncSession, Depends(get_db_session)],
    tokens: Annotated[TokenService, Depends(get_token_service)],
    tenant_id: Annotated[UUID, Depends(get_default_tenant_id)],
) -> LoginUseCase:
    return LoginUseCase(
        SqlAlchemyUserRepository(session),
        tokens,
        SqlAlchemyAuditLogRepository(session),
        default_tenant_id=tenant_id,
    )


async def get_me_use_case(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> GetMeUseCase:
    return GetMeUseCase(SqlAlchemyUserRepository(session))


async def get_current_user(
    request: Request,
    creds: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    tokens: Annotated[TokenService, Depends(get_token_service)],
    me: Annotated[GetMeUseCase, Depends(get_me_use_case)],
) -> CurrentUser:
    if creds is None or creds.scheme.lower() != "bearer":
        raise UnauthorizedError("Missing bearer token")
    try:
        payload = tokens.decode(creds.credentials)
        user_id = UUID(payload["sub"])
        tenant_id = UUID(payload["tenant_id"])
    except Exception as exc:
        raise UnauthorizedError("Invalid token") from exc
    user = await me.execute(tenant_id, user_id)
    request.state.user = user
    return CurrentUser(user=user, tenant_id=tenant_id)


def require_permission(permission: str):
    async def _dep(
        current: Annotated[CurrentUser, Depends(get_current_user)],
        policy: Annotated[RbacPolicy, Depends(get_rbac_policy)],
    ) -> CurrentUser:
        try:
            policy.require(current.user.permission_codes, permission)
        except PermissionError as exc:
            raise ForbiddenError(str(exc)) from exc
        return current

    return _dep
