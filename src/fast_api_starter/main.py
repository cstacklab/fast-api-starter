from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from fast_api_starter.api.router import api_router
from fast_api_starter.api.routes.version import router as version_router
from fast_api_starter.core.config import get_settings
from fast_api_starter.core.logging import configure_logging
from fast_api_starter.core.problem_details import register_problem_details_handlers
from fast_api_starter.core.request_id import RequestIdMiddleware
from fast_api_starter.db.init_db import create_database_schema


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    configure_logging(settings.log_level)

    if settings.create_tables_on_startup:
        await create_database_schema()

    yield


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(RequestIdMiddleware)

    app.include_router(version_router)
    app.include_router(api_router, prefix="/api")
    register_problem_details_handlers(app)
    return app


app = create_app()
