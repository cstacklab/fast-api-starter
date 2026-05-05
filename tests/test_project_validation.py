import os

from httpx import ASGITransport, AsyncClient

os.environ["CREATE_TABLES_ON_STARTUP"] = "false"

from fast_api_starter.main import app


async def test_create_project_when_name_is_missing_returns_validation_error() -> None:
    # Arrange
    transport = ASGITransport(app=app)

    # Act
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/projects", json={"description": "Missing name"})

    # Assert
    assert response.status_code == 422
