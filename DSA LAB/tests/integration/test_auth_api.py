"""Integration: login + /me against running Compose API.

Requires `docker compose up` with healthy api on :8000.
"""

from __future__ import annotations

import os

import httpx
import pytest

BASE_URL = os.getenv("AIGUARD_API_BASE", "http://127.0.0.1:8000")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@bharat.ai")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "change_me_admin_password")


def _api_up() -> bool:
    try:
        r = httpx.get(f"{BASE_URL}/health", timeout=2.0)
        return r.status_code == 200
    except Exception:
        return False


@pytest.fixture(scope="module")
def api_base() -> str:
    if not _api_up():
        pytest.skip("API not reachable — start Compose (api healthy on :8000)")
    return BASE_URL


def test_login_success(api_base: str) -> None:
    resp = httpx.post(
        f"{api_base}/api/v1/auth/login",
        json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD},
        timeout=10.0,
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["token_type"] == "bearer"
    assert "access_token" in data
    assert "admin" in data["roles"]


def test_login_bad_password(api_base: str) -> None:
    resp = httpx.post(
        f"{api_base}/api/v1/auth/login",
        json={"email": ADMIN_EMAIL, "password": "wrong-password"},
        timeout=10.0,
    )
    assert resp.status_code == 401
    body = resp.json()
    assert body["code"] == "unauthorized"


def test_me_requires_token(api_base: str) -> None:
    resp = httpx.get(f"{api_base}/api/v1/auth/me", timeout=10.0)
    assert resp.status_code == 401


def test_me_with_token(api_base: str) -> None:
    login = httpx.post(
        f"{api_base}/api/v1/auth/login",
        json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD},
        timeout=10.0,
    )
    token = login.json()["access_token"]
    resp = httpx.get(
        f"{api_base}/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
        timeout=10.0,
    )
    assert resp.status_code == 200, resp.text
    me = resp.json()
    assert me["email"] == ADMIN_EMAIL
    assert "admin" in me["roles"]
    assert "user:write" in me["permissions"]
