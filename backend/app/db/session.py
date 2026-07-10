from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase


from app.core.config import settings


from sqlalchemy.pool import NullPool

class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""


engine = create_async_engine(
    settings.DATABASE_URL,
    future=True,
    poolclass=NullPool,
)


async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


import asyncio
import logging

logger = logging.getLogger(__name__)

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for obtaining database sessions in FastAPI routes."""
    async with async_session_maker() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db_with_retry(max_retries: int = 10, initial_delay: float = 1.0, max_delay: float = 16.0):
    """
    Initializes the database by running metadata.create_all.
    Retries with exponential backoff on connection failure.
    """
    delay = initial_delay
    for attempt in range(1, max_retries + 1):
        try:
            logger.info(f"Database connection attempt {attempt} of {max_retries}...")
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            logger.info("Database connection and initialization successful!")
            return
        except Exception as e:
            logger.warning(
                f"Database connection attempt {attempt} failed: {e}. "
                f"Retrying in {delay:.2f} seconds..."
            )
            if attempt == max_retries:
                logger.error("Max database connection retries reached. Failing database initialization.")
                raise
            await asyncio.sleep(delay)
            delay = min(delay * 2, max_delay)
