import os

from httpx import ASGITransport, AsyncClient

os.environ["CREATE_TABLES_ON_STARTUP"] = "false"

from fast_api_starter.main import app


async def test_get_version_returns_application_version() -> None:
    # Arrange
    request_id = "version-request"
    transport = ASGITransport(app=app)

    # Act
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/version", headers={"X-Request-ID": request_id})

    # Assert
    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == request_id
    assert response.json() == {
        "application": "Fast API Starter",
        "version": "0.1.0",
        "informationalVersion": "0.1.0",
    }
