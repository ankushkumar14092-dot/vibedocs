"""Unit tests: password hashing."""

from aiguard_application.auth.password import hash_password, verify_password


def test_hash_and_verify_roundtrip() -> None:
    hashed = hash_password("secret-password")
    assert hashed != "secret-password"
    assert verify_password(hashed, "secret-password") is True
    assert verify_password(hashed, "wrong") is False
