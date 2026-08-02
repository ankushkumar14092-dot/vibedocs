"""Pure RBAC policy — no framework imports."""

from __future__ import annotations

KNOWN_PERMISSIONS = frozenset(
    {
        "*:read",
        "camera:write",
        "alert:ack",
        "user:write",
        "settings:write",
    }
)

ROLE_DEFAULT_PERMISSIONS: dict[str, frozenset[str]] = {
    "admin": frozenset(KNOWN_PERMISSIONS),
    "operator": frozenset({"*:read", "alert:ack"}),
    "viewer": frozenset({"*:read"}),
}


class RbacPolicy:
    """Permission checks for authenticated users."""

    def allows(self, permission_codes: tuple[str, ...] | set[str], required: str) -> bool:
        perms = set(permission_codes)
        if required in perms:
            return True
        # wildcard read covers any :read permission
        if required.endswith(":read") and "*:read" in perms:
            return True
        return False

    def require(self, permission_codes: tuple[str, ...] | set[str], required: str) -> None:
        if not self.allows(permission_codes, required):
            raise PermissionError(f"missing permission: {required}")
