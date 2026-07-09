import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.db.session import async_session_maker
from app.main import app


def test_health_endpoint():
    """Test that the health endpoint returns 200 OK and reports healthy database."""
    with TestClient(app) as client:
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["database"] == "healthy"


@pytest.mark.asyncio
async def test_table_exists():
    """Test that signature_request table is created automatically during lifespan startup."""
    with TestClient(app):
        async with async_session_maker() as session:
            result = await session.execute(
                text("SELECT COUNT(*) FROM signature_request")
            )
            count = result.scalar()
            assert count is not None
