import asyncio

import httpx

from core.config.scraper_session import db_manager
from core.load.load import DataLoader
from core.scraper.extraction import StreamingCommunityScraper


async def main():
    async with httpx.AsyncClient() as client:
        # Initialize Scraper
        scraper = StreamingCommunityScraper(client=client)

        # Initialize Database Session
        async with db_manager.async_session_maker() as session:
            loader = DataLoader(session=session)

            # Start the scraping process
            await scraper.run(loader=loader)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nScraper stopped by user.")
    except Exception as e:
        print(f"Fatal error: {e}")
