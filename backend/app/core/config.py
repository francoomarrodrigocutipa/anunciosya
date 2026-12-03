from functools import lru_cache

from pydantic import AnyHttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="ANUNCIOSYA_",
        extra="ignore",
    )

    environment: str = "local"
    debug: bool = False
    session_ttl_hours: int = 168
    session_cookie_secure: bool = False
    cors_origins: list[AnyHttpUrl] = [
        AnyHttpUrl("http://127.0.0.1:5173"),
        AnyHttpUrl("http://localhost:5173"),
    ]
    database_url: str = (
        "postgresql+asyncpg://anunciosya:change-me@localhost:5432/anunciosya"
    )
    test_database_url: str | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()
