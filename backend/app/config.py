"""Application configuration loaded exclusively from environment variables."""

import os
from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application settings."""

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: Literal["dev", "test", "prod"] = "dev"
    app_name: str = "UDYAM"
    log_level: str = "INFO"
    allowed_origins: str = "http://localhost:3000,http://localhost:8080"

    # Security
    jwt_secret: str = Field(
        default="dev-only-insecure-secret-change-in-prod-32chars",
        min_length=16,
    )
    field_encryption_key: str = ""

    # Database
    database_url: str = "sqlite+pysqlite:///./bizpilot_dev.db"
    supabase_db_pooler_url: str = ""
    supabase_db_direct_url: str = ""

    # Supabase
    supabase_url: str = ""
    supabase_anon_key: str = ""
    supabase_service_role_key: str = ""
    supabase_jwks_url: str = ""
    supabase_jwt_secret: str = ""

    # LLM
    llm_provider: Literal["gemini", "openai", "claude", "mock"] = "gemini"
    llm_api_key: str = ""
    llm_model_main: str = "gemini-2.5-flash"
    llm_model_fast: str = "gemini-2.5-flash-lite"
    agent_max_steps: int = 8
    default_spend_limit: float = 5000.0

    # Integrations
    redis_url: str = ""
    whatsapp_provider: Literal["meta", "twilio"] = "meta"
    whatsapp_access_token: str = ""
    whatsapp_phone_number_id: str = ""
    whatsapp_verify_token: str = ""
    whatsapp_app_secret: str = ""
    twilio_sid: str = ""
    twilio_token: str = ""
    whatsapp_from: str = ""
    telegram_bot_token: str = ""
    razorpay_key_id: str = ""
    razorpay_key_secret: str = ""
    razorpay_webhook_secret: str = ""
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_pass: str = ""
    firebase_credentials: str = ""
    sentry_dsn: str = ""

    # Operational defaults
    storage_path: str = "./local_storage"
    quiet_hours_start: str = "21:00"
    quiet_hours_end: str = "08:00"

    @property
    def active_database_url(self) -> str:
        """Return pooler URL in Postgres setups, else /tmp SQLite on Vercel or local SQLite."""
        if self.supabase_db_pooler_url:
            url = self.supabase_db_pooler_url.strip()
            if url.startswith("postgres://"):
                return "postgresql+psycopg://" + url.removeprefix("postgres://")
            if url.startswith("postgresql://"):
                return "postgresql+psycopg://" + url.removeprefix("postgresql://")
            return url
        if os.getenv("VERCEL") and self.database_url.startswith("sqlite"):
            return "sqlite+pysqlite:////tmp/bizpilot_dev.db"
        return self.database_url

    @property
    def cors_origins(self) -> list[str]:
        """Parse comma-separated CORS origins."""
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
