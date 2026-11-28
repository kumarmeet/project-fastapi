from collections.abc import AsyncGenerator
from sqlmodel.ext.asyncio.session import AsyncSession

from sqlalchemy.ext.asyncio import (
    async_sessionmaker,
    create_async_engine,
)

from sqlmodel import SQLModel

from config import Config

# Async database engine
async_engine = create_async_engine(
    url=Config.DATABASE_URL,
    echo=True,
)

# Session factory
SessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


# Initialize database
async def init_db():
    # from books.models import Book

    async with async_engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


# FastAPI database dependency
async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        try:
            yield session
            await session.commit()  # Commit only if the request succeeded completely
        except Exception:
            await session.rollback()  # Roll back everything if ANY error happened
            raise
