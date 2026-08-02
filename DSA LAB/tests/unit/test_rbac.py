"""Unit tests: RBAC policy."""

import pytest

from aiguard_domain.rules import RbacPolicy


def test_admin_allows_all() -> None:
    policy = RbacPolicy()
    perms = ("*:read", "camera:write", "alert:ack", "user:write", "settings:write")
    assert policy.allows(perms, "camera:write")
    assert policy.allows(perms, "user:write")
    assert policy.allows(perms, "alert:ack")


def test_viewer_read_only() -> None:
    policy = RbacPolicy()
    perms = ("*:read",)
    assert policy.allows(perms, "*:read")
    assert policy.allows(perms, "camera:read")  # wildcard read
    assert not policy.allows(perms, "camera:write")
    assert not policy.allows(perms, "alert:ack")


def test_operator_can_ack() -> None:
    policy = RbacPolicy()
    perms = ("*:read", "alert:ack")
    assert policy.allows(perms, "alert:ack")
    assert not policy.allows(perms, "user:write")


def test_require_raises() -> None:
    policy = RbacPolicy()
    with pytest.raises(PermissionError):
        policy.require(("*:read",), "user:write")
