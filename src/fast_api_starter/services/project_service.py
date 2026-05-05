from typing import Annotated
from uuid import UUID

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from fast_api_starter.core.database import get_db_session
from fast_api_starter.repositories.project_repository import ProjectRepository
from fast_api_starter.schemas.project import (
    CreateProjectRequest,
    PaginatedProjectsResponse,
    ProjectResponse,
    UpdateProjectRequest,
)


class ProjectService:
    def __init__(self, repository: ProjectRepository) -> None:
        self._repository = repository

    async def list_projects(self, *, limit: int, offset: int) -> PaginatedProjectsResponse:
        projects, total = await self._repository.list_projects(limit=limit, offset=offset)

        return PaginatedProjectsResponse(
            items=[ProjectResponse.model_validate(project) for project in projects],
            limit=limit,
            offset=offset,
            total=total,
        )

    async def get_project(self, project_id: UUID) -> ProjectResponse | None:
        project = await self._repository.get_project(project_id)
        if project is None:
            return None

        return ProjectResponse.model_validate(project)

    async def create_project(self, request: CreateProjectRequest) -> ProjectResponse:
        project = await self._repository.create_project(request)
        return ProjectResponse.model_validate(project)

    async def update_project(
        self,
        project_id: UUID,
        request: UpdateProjectRequest,
    ) -> ProjectResponse | None:
        project = await self._repository.update_project(project_id, request)
        if project is None:
            return None

        return ProjectResponse.model_validate(project)

    async def delete_project(self, project_id: UUID) -> bool:
        return await self._repository.delete_project(project_id)


def get_project_service(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> ProjectService:
    return ProjectService(ProjectRepository(session))
