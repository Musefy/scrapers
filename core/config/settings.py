from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Database Settings
    ASYNC_DATABASE_URL: str
    DATABASE_URL: str

    # Scraper Settings
    SCRAPER_TIMEOUT: int = 15
    SCRAPER_SLEEP_TIME: float = 0.5

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache()
def get_settings() -> Settings:
    return Settings()
