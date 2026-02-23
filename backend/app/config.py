from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "GEO Ad Platform"
    app_env: str = "development"
    debug: bool = True

    database_url: str = "sqlite+aiosqlite:///./geo_platform.db"

    openai_api_key: str = ""
    openai_model: str = "gpt-4o"

    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    class Config:
        env_file = ".env"

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]


@lru_cache()
def get_settings() -> Settings:
    return Settings()
