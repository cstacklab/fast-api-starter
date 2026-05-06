import os

from httpx import ASGITransport, AsyncClient

os.environ["CREATE_TABLES_ON_STARTUP"] = "false"

from fast_api_starter.main import app


async def test_create_project_when_name_is_missing_returns_validation_error() -> None:
    # Arrange
    request_id = "validation-request"
    transport = ASGITransport(app=app)

    # Act
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/projects",
            json={"description": "Missing name"},
            headers={"X-Request-ID": request_id},
        )

    # Assert
    assert response.status_code == 422
    assert response.headers["content-type"] == "application/problem+json"
    assert response.headers["X-Request-ID"] == request_id
    assert response.json()["title"] == "Unprocessable Entity"
    assert response.json()["status"] == 422
    assert response.json()["requestId"] == request_id
    assert response.json()["errors"]
