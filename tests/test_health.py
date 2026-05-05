import os

from httpx import ASGITransport, AsyncClient

os.environ["CREATE_TABLES_ON_STARTUP"] = "false"

from fast_api_starter.main import app


async def test_get_health_returns_healthy_status() -> None:
    # Arrange
    transport = ASGITransport(app=app)

    # Act
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/health")

    # Assert
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}
