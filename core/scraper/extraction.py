import asyncio
from typing import Any, Dict, Generator, List, Optional, Tuple

import httpx

from core.config.scraper_logger import logger
from core.config.settings import get_settings
from core.erros.scraper_decorators import handle_scraper_errors, retry_request
from core.models.film import ScrapingFilm
from core.models.tv import ScrapingTV


class StreamingCommunityScraper:
    API_URL = "https://streamingcommunityz.money/api/archive"

    def __init__(self, client: httpx.AsyncClient, max_concurrent: int = 1):
        self.settings = get_settings()
        self.client = client
        self.semaphore = asyncio.Semaphore(max_concurrent)
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json, text/plain, */*",
            "X-Requested-With": "XMLHttpRequest",
        }

    @handle_scraper_errors
    @retry_request(max_retries=3)
    async def fetch_chunk(
        self, content_type: str, year: Optional[int] = None, offset: int = 0
    ) -> List[Dict[str, Any]]:
        """Fetches a single chunk of data using a semaphore to limit concurrency."""
        params = {"lang": "it", "type": content_type, "offset": offset}
        if year:
            params["year"] = year

        async with self.semaphore:
            response = await self.client.get(
                self.API_URL,
                headers=self.headers,
                params=params,
                timeout=self.settings.SCRAPER_TIMEOUT,
            )
            response.raise_for_status()
            data = response.json()

        return self._extract_titles(data)

    def _extract_titles(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        titles = data.get("titles")
        if isinstance(titles, list):
            return titles
        elif isinstance(titles, dict):
            return titles.get("data", [])
        return []

    async def scrape_by_filter(
        self,
        content_type: str,
        year: Optional[int] = None,
        loader: Optional[Any] = None,
    ):
        """Scrapes all items for a specific filter (infinite scroll)."""
        offset = 0
        while True:
            chunk = await self.fetch_chunk(content_type, year, offset)
            if not chunk:
                break

            for item in chunk:
                model = self._parse_item(item, content_type)
                if loader:
                    row = model.to_db_row()
                    await loader.add(row)
                else:
                    logger.info(f"Found {content_type.upper()}: {model.name}")

            if len(chunk) < 60:
                break
            offset += 60
            # Optional sleep removed/reduced because we are concurrent across years now
            # await asyncio.sleep(self.settings.SCRAPER_SLEEP_TIME)

    def _parse_item(self, item: Dict[str, Any], content_type: str) -> Any:
        if content_type == "movie":
            return ScrapingFilm(**item)
        return ScrapingTV(**item)

    def filter_generator(self) -> Generator[Tuple[str, int], None, None]:
        """Yields combinations of content type and year based on requirements."""
        content_types = ["movie", "tv"]
        years = list(range(2026, 1999, -1))
        years += list(range(1990, 1909, -10))

        for c_type in content_types:
            for year in years:
                yield c_type, year

    async def run(self, loader: Optional[Any] = None):
        """Starts the scraping process in parallel for all filters."""
        tasks = []
        for c_type, year in self.filter_generator():
            tasks.append(self.scrape_by_filter(c_type, year, loader))

        logger.info(
            f"Starting parallel scraping with {len(tasks)} filter combinations."
        )
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Check for exceptions in results
        for i, res in enumerate(results):
            if isinstance(res, Exception):
                logger.error(f"Task {i} failed with exception: {res}")

        # Final flush for any remaining items in buffer
        if loader:
            await loader.flush_all()
        logger.info("Scraping completed.")
