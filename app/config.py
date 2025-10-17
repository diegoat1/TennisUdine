"""Application settings and environment configuration."""

from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Typed configuration loaded from environment variables."""

    api_title: str = "Tennis Udine API"
    api_version: str = "0.1.0"

    database_url: str = Field(
        default="postgresql+psycopg://postgres:postgres@localhost:5432/tennis_udine",
        description="SQLAlchemy connection string.",
    )

    access_token_expire_minutes: int = 60 * 24
    refresh_token_expire_minutes: int = 60 * 24 * 7
    jwt_secret_key: str = Field(default="change-this-secret", min_length=32)
    jwt_refresh_secret_key: str = Field(default="change-this-refresh-secret", min_length=32)
    jwt_algorithm: str = "HS256"
    rating_algorithm: str = Field(default="elo", pattern="^(elo|glicko2)$")
    glicko_default_rating_deviation: float = 350.0
    glicko_default_volatility: float = 0.06
    glicko_tau: float = 0.5
    glicko_min_rating_deviation: float = 30.0
    initial_rating_default: int = 1200
    initial_rating_band_step: int = 75
    log_level: str = Field(default="INFO", description="Logging level for the application.")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()


__all__ = ["Settings", "get_settings"]
