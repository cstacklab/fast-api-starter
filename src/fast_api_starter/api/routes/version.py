from importlib.metadata import PackageNotFoundError, metadata, version

from fastapi import APIRouter
from pydantic import BaseModel, Field

from fast_api_starter.core.config import get_settings

PACKAGE_NAME = "fast-api-starter"

router = APIRouter()


class VersionResponse(BaseModel):
    application: str
    version: str
    informational_version: str | None = Field(
        default=None,
        serialization_alias="informationalVersion",
    )


@router.get("/version", response_model=VersionResponse)
async def get_version() -> VersionResponse:
    settings = get_settings()
    return VersionResponse(
        application=settings.app_name,
        version=get_package_version(),
        informational_version=get_informational_version(),
    )


def get_package_version() -> str:
    try:
        return version(PACKAGE_NAME)
    except PackageNotFoundError:
        return "0.0.0"


def get_informational_version() -> str | None:
    try:
        package_metadata = metadata(PACKAGE_NAME)
    except PackageNotFoundError:
        return None

    return package_metadata.get("Version")
