from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = Field(
        default="postgresql+asyncpg://aiguard:aiguard_dev_change_me@localhost:5432/aiguard",
        alias="DATABASE_URL",
    )
    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")
    jwt_secret: str = Field(default="change_me_to_a_long_random_secret", alias="JWT_SECRET")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    jwt_expire_minutes: int = Field(default=60, alias="JWT_EXPIRE_MINUTES")
    jwt_issuer: str = Field(default="aiguard-api", alias="JWT_ISSUER")
    jwt_audience: str = Field(default="aiguard-web", alias="JWT_AUDIENCE")
    admin_email: str = Field(default="admin@bharat.ai", alias="ADMIN_EMAIL")
    admin_password: str = Field(default="change_me_admin_password", alias="ADMIN_PASSWORD")
    cors_origins: str = Field(
        default="http://localhost:3000,http://localhost:8080",
        alias="CORS_ORIGINS",
    )
    default_tenant_slug: str = "bharat-ai"
    default_tenant_name: str = "Bharat.ai"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


def get_settings() -> Settings:
    return Settings()
