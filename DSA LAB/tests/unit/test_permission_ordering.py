"""Unit: permissions / roles sorting for deterministic API responses."""

from datetime import UTC, datetime
from uuid import uuid4

from aiguard_domain.entities.user import User
from aiguard_infrastructure.persistence.models import PermissionRow, RoleRow, UserRow
from aiguard_infrastructure.persistence.user_repository import _to_domain


def test_permission_codes_sorted_alphabetically() -> None:
    user = User(
        id=uuid4(),
        tenant_id=uuid4(),
        email="a@b.c",
        password_hash="x",
        full_name="A",
        status="active",
        role_codes=("viewer", "admin"),
        permission_codes=("user:write", "*:read", "alert:ack"),
        last_login_at=None,
        created_at=datetime.now(UTC),
    )
    # Domain may hold unsorted; API layer sorts — repository also sorts
    assert sorted(user.permission_codes) == [
        "*:read",
        "alert:ack",
        "user:write",
    ]


def test_to_domain_sorts_permissions() -> None:
    p_write = PermissionRow(id=uuid4(), code="user:write", description="")
    p_read = PermissionRow(id=uuid4(), code="*:read", description="")
    p_ack = PermissionRow(id=uuid4(), code="alert:ack", description="")
    role = RoleRow(id=uuid4(), code="admin", name="Administrator")
    role.permissions = [p_write, p_ack, p_read]
    row = UserRow(
        id=uuid4(),
        tenant_id=uuid4(),
        email="admin@bharat.ai",
        password_hash="hash",
        full_name="Admin",
        status="active",
        created_at=datetime.now(UTC),
    )
    row.roles = [role]
    domain = _to_domain(row)
    assert domain.permission_codes == (
        "*:read",
        "alert:ack",
        "user:write",
    )
