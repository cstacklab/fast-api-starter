import os

from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

os.environ["CREATE_TABLES_ON_STARTUP"] = "false"

from fast_api_starter.core.problem_details import register_problem_details_handlers
from fast_api_starter.core.request_id import RequestIdMiddleware
from fast_api_starter.main import app


async def test_not_found_returns_problem_details() -> None:
    # Arrange
    request_id = "not-found-request"
    transport = ASGITransport(app=app)

    # Act
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/not-found", headers={"X-Request-ID": request_id})

    # Assert
    assert response.status_code == 404
    assert response.headers["content-type"] == "application/problem+json"
    assert response.headers["X-Request-ID"] == request_id
    assert response.json() == {
        "type": "https://tools.ietf.org/html/rfc9110#section-15.5.5",
        "title": "Not Found",
        "status": 404,
        "instance": "/api/not-found",
        "detail": "Not Found",
        "requestId": request_id,
    }


async def test_unhandled_exception_returns_problem_details() -> None:
    # Arrange
    request_id = "error-request"
    test_app = FastAPI()
    test_app.add_middleware(RequestIdMiddleware)
    register_problem_details_handlers(test_app)

    @test_app.get("/error")
    async def get_error() -> None:
        raise RuntimeError("Boom")

    transport = ASGITransport(app=test_app, raise_app_exceptions=False)

    # Act
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/error", headers={"X-Request-ID": request_id})

    # Assert
    assert response.status_code == 500
    assert response.headers["content-type"] == "application/problem+json"
    assert response.headers["X-Request-ID"] == request_id
    assert response.json() == {
        "type": "https://tools.ietf.org/html/rfc9110#section-15.6.1",
        "title": "Internal Server Error",
        "status": 500,
        "instance": "/error",
        "detail": "An unexpected error occurred.",
        "requestId": request_id,
    }
