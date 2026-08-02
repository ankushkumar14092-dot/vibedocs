from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from aiguard_domain.entities.user import User
from aiguard_infrastructure.persistence.models import RoleRow, UserRow


def _to_domain(row: UserRow) -> User:
    role_codes = tuple(sorted({r.code for r in row.roles}))
    perm_codes: set[str] = set()
    for role in row.roles:
        for perm in role.permissions:
            perm_codes.add(perm.code)
    return User(
        id=row.id,
        tenant_id=row.tenant_id,
        email=row.email,
        password_hash=row.password_hash,
        full_name=row.full_name,
        status=row.status,
        role_codes=role_codes,
        permission_codes=tuple(sorted(perm_codes)),
        last_login_at=row.last_login_at,
        created_at=row.created_at,
        deleted_at=row.deleted_at,
    )


class SqlAlchemyUserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    def _base_query(self):
        return (
            select(UserRow)
            .options(selectinload(UserRow.roles).selectinload(RoleRow.permissions))
            .where(UserRow.deleted_at.is_(None))
        )

    async def get_by_email(self, tenant_id: UUID, email: str) -> User | None:
        stmt = self._base_query().where(
            UserRow.tenant_id == tenant_id,
            UserRow.email == email.lower(),
        )
        row = (await self._session.execute(stmt)).scalar_one_or_none()
        return _to_domain(row) if row else None

    async def get_by_id(self, tenant_id: UUID, user_id: UUID) -> User | None:
        stmt = self._base_query().where(
            UserRow.tenant_id == tenant_id,
            UserRow.id == user_id,
        )
        row = (await self._session.execute(stmt)).scalar_one_or_none()
        return _to_domain(row) if row else None

    async def update_last_login(self, tenant_id: UUID, user_id: UUID) -> None:
        stmt = select(UserRow).where(
            UserRow.tenant_id == tenant_id,
            UserRow.id == user_id,
            UserRow.deleted_at.is_(None),
        )
        row = (await self._session.execute(stmt)).scalar_one_or_none()
        if row is None:
            return
        row.last_login_at = datetime.now(UTC)
        await self._session.flush()
