import os
from uuid import UUID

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


async def test_response_includes_generated_request_id() -> None:
    # Arrange
    transport = ASGITransport(app=app)

    # Act
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/health")

    # Assert
    assert response.status_code == 200
    assert UUID(response.headers["X-Request-ID"])


async def test_response_preserves_incoming_request_id() -> None:
    # Arrange
    request_id = "test-request-id"
    transport = ASGITransport(app=app)

    # Act
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/health", headers={"X-Request-ID": request_id})

    # Assert
    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == request_id
