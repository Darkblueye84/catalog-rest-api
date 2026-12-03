from functools import lru_cache
import os


@lru_cache
def get_settings():
    return Settings()


class Settings:
    """Application configuration from environment variables."""

    def __init__(self) -> None:
        self.database_url: str = os.getenv(
            "DATABASE_URL",
            "postgresql+psycopg://catalog:catalog@localhost:5432/catalog",
        )
        self.require_auth: bool = os.getenv("REQUIRE_AUTH", "true").lower() in (
            "1",
            "true",
            "yes",
        )
        self.log_level: str = os.getenv("LOG_LEVEL", "INFO")
        self.app_name: str = os.getenv("APP_NAME", "catalog-rest-api")
        self.api_prefix: str = os.getenv("API_PREFIX", "/api/v1")