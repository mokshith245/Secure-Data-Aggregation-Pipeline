"""Async database connection management with PostgreSQL + SQLite fallback."""

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from pipeline.config.settings import settings


def create_engine():
    """Create async engine with appropriate settings."""
    url = settings.database.effective_url
    kwargs = {
        "echo": False,
        "pool_pre_ping": True,
    }
    if "sqlite" in url:
        # SQLite doesn't support pool settings
        kwargs.pop("pool_pre_ping")
    else:
        kwargs["pool_size"] = 10
        kwargs["max_overflow"] = 20

    return create_async_engine(url, **kwargs)


engine = create_engine()
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_session() -> AsyncSession:
    """Get a new async database session."""
    async with async_session() as session:
        yield session


async def init_db():
    """Create all tables."""
    from pipeline.db.models import Base
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def close_db():
    """Dispose of the engine."""
    await engine.dispose()
