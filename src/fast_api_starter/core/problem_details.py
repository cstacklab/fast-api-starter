import logging
from http import HTTPStatus
from typing import Any

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from fast_api_starter.core.request_id import REQUEST_ID_HEADER, get_request_id

logger = logging.getLogger(__name__)

PROBLEM_JSON = "application/problem+json"
RFC_9110_SECTION_BY_STATUS = {
    400: "15.5.1",
    401: "15.5.2",
    403: "15.5.4",
    404: "15.5.5",
    405: "15.5.6",
    409: "15.5.10",
    422: "15.5.21",
    500: "15.6.1",
}


def register_problem_details_handlers(app: FastAPI) -> None:
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)


async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    status_code = exc.status_code
    detail = exc.detail if isinstance(exc.detail, str) else None
    extensions = {"errors": exc.detail} if detail is None and exc.detail is not None else None

    return problem_details_response(
        request,
        status_code=status_code,
        detail=detail,
        headers=exc.headers,
        extensions=extensions,
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    return problem_details_response(
        request,
        status_code=422,
        detail="One or more validation errors occurred.",
        extensions={"errors": exc.errors()},
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception(
        "Unhandled exception while processing %s %s",
        request.method,
        request.url.path,
        exc_info=exc,
    )

    return problem_details_response(
        request,
        status_code=500,
        detail="An unexpected error occurred.",
    )


def problem_details_response(
    request: Request,
    *,
    status_code: int,
    detail: str | None = None,
    headers: dict[str, str] | None = None,
    extensions: dict[str, Any] | None = None,
) -> JSONResponse:
    status = HTTPStatus(status_code)
    body: dict[str, Any] = {
        "type": problem_type(status_code),
        "title": status.phrase,
        "status": status_code,
        "instance": request.url.path,
    }

    if detail:
        body["detail"] = detail

    request_id = getattr(request.state, "request_id", None) or get_request_id()
    response_headers = dict(headers or {})
    if request_id:
        body["requestId"] = request_id
        response_headers.setdefault(REQUEST_ID_HEADER, request_id)

    if extensions:
        body.update(extensions)

    return JSONResponse(
        content=jsonable_encoder(body),
        status_code=status_code,
        headers=response_headers,
        media_type=PROBLEM_JSON,
    )


def problem_type(status_code: int) -> str:
    section = RFC_9110_SECTION_BY_STATUS.get(status_code)
    if section is None:
        return "about:blank"

    return f"https://tools.ietf.org/html/rfc9110#section-{section}"
