from typing import Any, Dict, List, Type

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from core.config.scraper_logger import logger


class DataLoader:
    def __init__(self, session: AsyncSession, batch_size: int = 100):
        self.session = session
        self.batch_size = batch_size
        # Buffers for different model types
        self._buffers: Dict[Type, List[Any]] = {}

    async def add(self, model_instance: Any):
        """
        Adds a model instance to the buffer. Flushes if batch_size is reached.
        """
        model_type = type(model_instance)
        if model_type not in self._buffers:
            self._buffers[model_type] = []

        self._buffers[model_type].append(model_instance)

        if len(self._buffers[model_type]) >= self.batch_size:
            await self.flush(model_type)

    async def flush_all(self):
        """Flushes all buffers."""
        for model_type in list(self._buffers.keys()):
            await self.flush(model_type)

    async def flush(self, model_type: Type):
        """
        Performs a batch upsert for a specific model type.
        """
        instances = self._buffers.get(model_type, [])
        if not instances:
            return

        table = model_type.__table__

        # Prepare data for batch insert
        data_list = []
        for instance in instances:
            data = {
                c.name: getattr(instance, c.name)
                for c in table.columns
                if getattr(instance, c.name) is not None and c.name != "id"
            }
            data_list.append(data)

        if not data_list:
            self._buffers[model_type] = []
            return

        # Build bulk upsert statement
        stmt = insert(table).values(data_list)

        update_dict = {
            c.name: stmt.excluded[c.name]
            for c in table.columns
            if c.name not in ["id", "scraped_id"]
        }

        stmt = stmt.on_conflict_do_update(
            index_elements=["scraped_id"], set_=update_dict
        )

        try:
            await self.session.execute(stmt)
            await self.session.commit()
            logger.info(
                f"Successfully batch upserted {len(data_list)} {model_type.__name__} items."
            )
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Failed to batch upsert {model_type.__name__}: {e}")
            # Optionally retry or raise
            raise
        finally:
            # Clear buffer after attempt
            self._buffers[model_type] = []
