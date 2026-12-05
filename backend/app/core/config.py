from functools import lru_cache
from pathlib import Path
from uuid import UUID

from pydantic import AnyHttpUrl, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.database.urls import async_database_url

GOOGLE_CALLBACK_PATH = "/api/v1/auth/google/callback"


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
    static_dir: Path | None = None
    test_payment_simulation: bool = False
    payment_reviewer_ids: frozenset[UUID] = frozenset()
    google_client_id: str = ""
    google_client_secret: SecretStr = SecretStr("")
    google_redirect_uri: AnyHttpUrl | None = None
    google_frontend_origin: AnyHttpUrl | None = None

    @property
    def payment_simulation_enabled(self) -> bool:
        return self.environment in {"test", "e2e"} and self.test_payment_simulation

    @model_validator(mode="after")
    def validate_google_urls(self) -> "Settings":
        callback = self.google_redirect_uri
        frontend = self.google_frontend_origin
        for url in (callback, frontend):
            if url is None:
                continue
            if url.username or url.password or url.query is not None or url.fragment is not None:
                raise ValueError("Las URL de Google no admiten credenciales, query ni fragmento.")
            if url.scheme != "https" and url.host not in {"localhost", "127.0.0.1"}:
                raise ValueError("Las URL de Google requieren HTTPS excepto en local.")
        if callback and callback.path != GOOGLE_CALLBACK_PATH:
            raise ValueError(f"La ruta de retorno de Google debe ser {GOOGLE_CALLBACK_PATH}.")
        if callback and callback.scheme == "https" and not self.session_cookie_secure:
            raise ValueError("La URL HTTPS de Google requiere cookies de sesión seguras.")
        if frontend and frontend.path not in {None, "/"}:
            raise ValueError("El origen web de Google no debe incluir una ruta.")
        if callback and frontend and (callback.scheme, callback.host) != (
            frontend.scheme,
            frontend.host,
        ):
            raise ValueError("La web y el retorno de Google deben usar el mismo host y esquema.")
        return self

    @field_validator("database_url", "test_database_url", mode="before")
    @classmethod
    def normalize_database_urls(cls, value: str | None) -> str | None:
        return async_database_url(value) if value else value


@lru_cache
def get_settings() -> Settings:
    return Settings()
