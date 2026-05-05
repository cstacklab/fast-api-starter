from fast_api_starter.core.database import Base, engine
from fast_api_starter.models import project  # noqa: F401


async def create_database_schema() -> None:
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
