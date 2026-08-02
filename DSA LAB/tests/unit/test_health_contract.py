"""M0/M1 smoke: API /health contract."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

from fastapi.testclient import TestClient


def test_health_returns_service_field() -> None:
    # Avoid real DB/redis during unit smoke: patch lifespan side effects
    with (
        patch("api.main.init_engine"),
        patch("api.main.get_session_factory") as factory,
        patch("api.main.seed_auth", new_callable=AsyncMock),
    ):
        session = MagicMock()
        session.execute = AsyncMock()
        session.__aenter__ = AsyncMock(return_value=session)
        session.__aexit__ = AsyncMock(return_value=None)

        factory_obj = MagicMock()
        factory_obj.return_value = session
        # async with factory() as session
        cm = MagicMock()
        cm.__aenter__ = AsyncMock(return_value=session)
        cm.__aexit__ = AsyncMock(return_value=None)
        factory.return_value = MagicMock(return_value=cm)

        from api.main import app

        client = TestClient(app)
        response = client.get("/health")
        assert response.status_code == 200
        body = response.json()
        assert body["service"] == "api"
        assert body["status"] in {"ok", "degraded"}
