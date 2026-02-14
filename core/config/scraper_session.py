from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from core.config.scraper_logger import logger
from core.config.settings import get_settings


class DatabaseManager:
    def __init__(self):
        self.settings = get_settings()
        self.engine = create_async_engine(
            self.settings.ASYNC_DATABASE_URL,
            echo=False,
            future=True,
            pool_size=20,
            max_overflow=10,
        )
        self.async_session_maker = async_sessionmaker(
            self.engine, expire_on_commit=False, class_=AsyncSession
        )

    async def close(self):
        await self.engine.dispose()
        logger.info("Database connection closed.")


# Singleton instance
db_manager = DatabaseManager()
