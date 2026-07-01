from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

engine = None
SessionLocal = None


class Base(DeclarativeBase):
    pass


def _ensure_engine():
    global engine, SessionLocal
    if engine is None:
        engine = create_async_engine(settings.database_url, echo=settings.debug)
        SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    _ensure_engine()
    assert SessionLocal is not None
    async with SessionLocal() as session:
        yield session
