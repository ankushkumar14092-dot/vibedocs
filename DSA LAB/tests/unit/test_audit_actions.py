"""Unit tests: audit action constants."""

from aiguard_application.auth.audit_actions import LOGIN_FAILED, LOGIN_SUCCESS


def test_login_audit_action_names() -> None:
    assert LOGIN_SUCCESS == "LOGIN_SUCCESS"
    assert LOGIN_FAILED == "LOGIN_FAILED"
