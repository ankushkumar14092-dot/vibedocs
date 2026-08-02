"""Idempotent bootstrap seed: tenant, roles, permissions, admin user."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from aiguard_application.auth.password import hash_password
from aiguard_domain.rules.rbac import KNOWN_PERMISSIONS, ROLE_DEFAULT_PERMISSIONS
from aiguard_infrastructure.persistence.models import (
    PermissionRow,
    RolePermissionRow,
    RoleRow,
    TenantRow,
    UserRoleRow,
    UserRow,
)
from aiguard_shared.config import Settings


async def seed_auth(session: AsyncSession, settings: Settings) -> None:
    tenant = await _ensure_tenant(session, settings)
    roles = await _ensure_roles(session)
    perms = await _ensure_permissions(session)
    await _ensure_role_permissions(session, roles, perms)
    await _ensure_admin(session, settings, tenant, roles["admin"])
    await session.commit()


async def _ensure_tenant(session: AsyncSession, settings: Settings) -> TenantRow:
    stmt = select(TenantRow).where(TenantRow.slug == settings.default_tenant_slug)
    tenant = (await session.execute(stmt)).scalar_one_or_none()
    if tenant:
        return tenant
    tenant = TenantRow(
        name=settings.default_tenant_name,
        slug=settings.default_tenant_slug,
        status="active",
    )
    session.add(tenant)
    await session.flush()
    return tenant


async def _ensure_roles(session: AsyncSession) -> dict[str, RoleRow]:
    names = {
        "admin": "Administrator",
        "operator": "Operator",
        "viewer": "Viewer",
    }
    result: dict[str, RoleRow] = {}
    for code, name in names.items():
        row = (await session.execute(select(RoleRow).where(RoleRow.code == code))).scalar_one_or_none()
        if row is None:
            row = RoleRow(code=code, name=name)
            session.add(row)
            await session.flush()
        result[code] = row
    return result


async def _ensure_permissions(session: AsyncSession) -> dict[str, PermissionRow]:
    descriptions = {
        "*:read": "Read all resources",
        "camera:write": "Manage cameras",
        "alert:ack": "Acknowledge alerts",
        "user:write": "Manage users",
        "settings:write": "Change settings",
    }
    result: dict[str, PermissionRow] = {}
    for code in KNOWN_PERMISSIONS:
        row = (
            await session.execute(select(PermissionRow).where(PermissionRow.code == code))
        ).scalar_one_or_none()
        if row is None:
            row = PermissionRow(code=code, description=descriptions.get(code, code))
            session.add(row)
            await session.flush()
        result[code] = row
    return result


async def _ensure_role_permissions(
    session: AsyncSession,
    roles: dict[str, RoleRow],
    perms: dict[str, PermissionRow],
) -> None:
    for role_code, perm_codes in ROLE_DEFAULT_PERMISSIONS.items():
        role = roles[role_code]
        for code in perm_codes:
            perm = perms[code]
            exists = (
                await session.execute(
                    select(RolePermissionRow).where(
                        RolePermissionRow.role_id == role.id,
                        RolePermissionRow.permission_id == perm.id,
                    )
                )
            ).scalar_one_or_none()
            if exists is None:
                session.add(RolePermissionRow(role_id=role.id, permission_id=perm.id))
    await session.flush()


async def _ensure_admin(
    session: AsyncSession,
    settings: Settings,
    tenant: TenantRow,
    admin_role: RoleRow,
) -> None:
    email = settings.admin_email.strip().lower()
    stmt = select(UserRow).where(
        UserRow.tenant_id == tenant.id,
        UserRow.email == email,
        UserRow.deleted_at.is_(None),
    )
    user = (await session.execute(stmt)).scalar_one_or_none()
    if user is None:
        user = UserRow(
            tenant_id=tenant.id,
            email=email,
            password_hash=hash_password(settings.admin_password),
            full_name="AIGuard Admin",
            status="active",
        )
        session.add(user)
        await session.flush()
    link = (
        await session.execute(
            select(UserRoleRow).where(
                UserRoleRow.user_id == user.id,
                UserRoleRow.role_id == admin_role.id,
            )
        )
    ).scalar_one_or_none()
    if link is None:
        session.add(UserRoleRow(user_id=user.id, role_id=admin_role.id))
        await session.flush()
