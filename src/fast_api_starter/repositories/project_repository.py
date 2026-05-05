from uuid import UUID

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from fast_api_starter.models.project import Project
from fast_api_starter.schemas.project import CreateProjectRequest, UpdateProjectRequest


class ProjectRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_projects(self, *, limit: int, offset: int) -> tuple[list[Project], int]:
        total_query = select(func.count()).select_from(Project)
        total = await self._session.scalar(total_query)

        query: Select[tuple[Project]] = (
            select(Project).order_by(Project.created_at.desc()).limit(limit).offset(offset)
        )
        projects = list(await self._session.scalars(query))

        return projects, total or 0

    async def get_project(self, project_id: UUID) -> Project | None:
        return await self._session.get(Project, project_id)

    async def create_project(self, request: CreateProjectRequest) -> Project:
        project = Project(name=request.name, description=request.description)
        self._session.add(project)
        await self._session.commit()
        await self._session.refresh(project)
        return project

    async def update_project(
        self,
        project_id: UUID,
        request: UpdateProjectRequest,
    ) -> Project | None:
        project = await self.get_project(project_id)
        if project is None:
            return None

        project.name = request.name
        project.description = request.description
        await self._session.commit()
        await self._session.refresh(project)
        return project

    async def delete_project(self, project_id: UUID) -> bool:
        project = await self.get_project(project_id)
        if project is None:
            return False

        await self._session.delete(project)
        await self._session.commit()
        return True
