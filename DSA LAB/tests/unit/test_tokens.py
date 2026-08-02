"""Unit tests: JWT token service."""

from uuid import uuid4

import pytest
from jwt.exceptions import InvalidTokenError

from aiguard_application.auth.tokens import TokenService


def test_issue_and_decode_includes_standard_claims() -> None:
    svc = TokenService(secret="test-secret-key-32bytes-minimum!!", expire_minutes=5)
    uid = uuid4()
    tid = uuid4()
    token = svc.issue(user_id=uid, tenant_id=tid, roles=("admin",))
    payload = svc.decode(token)
    assert payload["sub"] == str(uid)
    assert payload["tenant_id"] == str(tid)
    assert payload["roles"] == ["admin"]
    assert payload["iss"] == "aiguard-api"
    assert payload["aud"] == "aiguard-web"
    assert isinstance(payload["jti"], str) and len(payload["jti"]) == 32
    assert "nbf" in payload
    assert "iat" in payload
    assert "exp" in payload


def test_decode_rejects_wrong_audience() -> None:
    issuer = TokenService(secret="test-secret-key-32bytes-minimum!!")
    token = issuer.issue(user_id=uuid4(), tenant_id=uuid4(), roles=("admin",))
    other = TokenService(
        secret="test-secret-key-32bytes-minimum!!",
        audience="other-audience",
    )
    with pytest.raises(InvalidTokenError):
        other.decode(token)


def test_decode_rejects_bad_token() -> None:
    svc = TokenService(secret="test-secret-key-32bytes-minimum!!")
    with pytest.raises(InvalidTokenError):
        svc.decode("not.a.token")
