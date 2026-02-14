import asyncio
import functools

import httpx

from core.config.scraper_logger import logger
from core.erros.scraper_exceptions import ParsingError, RequestError, ScraperError


def handle_scraper_errors(func):
    """Decorator to handle common scraper errors in async functions."""

    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error {e.response.status_code} in {func.__name__}: {e}")
            raise RequestError(f"HTTP error: {e}")
        except httpx.RequestError as e:
            logger.error(f"Request failed in {func.__name__}: {e}")
            raise RequestError(f"Network request failed: {e}")
        except ValueError as e:
            logger.error(f"Parsing failed in {func.__name__}: {e}")
            raise ParsingError(f"Data parsing failed: {e}")
        except ScraperError:
            raise
        except Exception as e:
            logger.exception(f"Unexpected error in {func.__name__}: {e}")
            raise ScraperError(f"Unexpected error: {e}")

    return wrapper


def retry_request(max_retries=3, delay=1):
    """Decorator to retry an async function if a RequestError occurs."""

    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            last_exception = None
            for i in range(max_retries):
                try:
                    return await func(*args, **kwargs)
                except RequestError as e:
                    last_exception = e
                    logger.warning(
                        f"Retry {i + 1}/{max_retries} for {func.__name__} after error: {e}"
                    )
                    await asyncio.sleep(delay * (i + 1))
            raise last_exception

        return wrapper

    return decorator
