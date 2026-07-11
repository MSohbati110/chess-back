from functools import cached_property, lru_cache
from typing import Any, ClassVar

from pydantic import PostgresDsn, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
  """Application settings following 12-factor app principles."""

  model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False, extra="ignore")

  VALID_LOG_LEVELS: ClassVar[set[str]] = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}

  # Application
  app_name: str = "FastAPI Backend"
  app_version: str = "0.1.0"
  debug: bool = True
  environment: str = "development"
  log_level: str = "INFO"
  web_port: int

  # API
  api_v1_prefix: str = "/api/v1"
  allowed_hosts: str
  cors_allowed_origins: str
  cors_allow_credentials: bool = True

  # Security
  secret_key: str
  algorithm: str = "HS256"
  access_token_expire_minutes: int = 30
  refresh_token_expire_days: int = 7

  # cookies
  auth_cookie: str = "refresh_token"
  auth_cookie_secure: bool = True
  auth_cookie_http_only: bool = True
  auth_cookie_samesite: str = "strict"

  # csrf trusted
  csrf_trusted_origins: str

  # Database (PostgreSQL)
  postgres_host: str
  postgres_user: str
  postgres_password: str
  postgres_db: str
  postgres_port: int = 5432
  database_url: PostgresDsn | None = None

  # DB pool
  db_echo: bool = False
  db_pool_size: int = 10
  db_max_overflow: int = 10
  db_pool_timeout: int = 30
  db_pool_recycle: int = 1800

  # Redis
  redis_host: str = "localhost"
  redis_port: int = 6379
  redis_db: int = 0
  redis_password: str | None = None

  # Observability
  enable_metrics: bool = True
  enable_tracing: bool = True
  otel_exporter_otlp_endpoint: str | None = None
  sentry_dsn: str | None = None

  # Rate limiting
  rate_limit_enabled: bool = True
  rate_limit_per_minute: int = 60

  # Workers
  workers: int = 4
  max_connections: int = 100
  pool_size: int = 20
  pool_max_overflow: int = 10

  # Graylog
  graylog_host: str
  graylog_port: int

  @cached_property
  def allowed_hosts_list(self) -> list[str]:
    return [h.strip() for h in self.allowed_hosts.split(",") if h.strip()]

  @cached_property
  def cors_allowed_origins_list(self) -> list[str]:
    return [h.strip() for h in self.cors_allowed_origins.split(",") if h.strip()]

  @cached_property
  def csrf_trusted_origins_list(self) -> list[str]:
    return [h.strip() for h in self.csrf_trusted_origins.split(",") if h.strip()]

  @field_validator("secret_key")
  @classmethod
  def validate_secret_key(cls, value: str) -> str:
    if len(value) < 50:
      raise ValueError("SECRET_KEY must be at least 50 characters long")
    if value.startswith("change-me"):
      raise ValueError("SECRET_KEY must not use placeholder value")
    return value

  @field_validator("log_level")
  @classmethod
  def validate_log_level(cls, value: str) -> str:
    value = value.upper()
    if value not in cls.VALID_LOG_LEVELS:
      raise ValueError(f"LOG_LEVEL must be one of: {', '.join(sorted(cls.VALID_LOG_LEVELS))}")
    return value

  @field_validator(
    "access_token_expire_minutes",
    "refresh_token_expire_days",
    "db_pool_size",
    "db_max_overflow",
    "db_pool_timeout",
    "db_pool_recycle",
    "redis_db",
    "rate_limit_per_minute",
    "workers",
    "max_connections",
    "pool_size",
    "pool_max_overflow",
  )
  @classmethod
  def validate_positive_int(cls, value: int, info: Any) -> int:
    if value < 0:
      raise ValueError(f"{info.field_name} must be a non-negative integer")
    return value

  @field_validator("postgres_port", "redis_port", "graylog_port", "web_port")
  @classmethod
  def validate_port(cls, value: int, info: Any) -> int:
    if not 1 <= value <= 65535:
      raise ValueError(f"{info.field_name} must be a valid port number")
    return value

  @field_validator("database_url", mode="before")
  @classmethod
  def assemble_db_connection(cls, v: str | None, info: Any) -> str:
    if isinstance(v, str) and v:
      return v
    return str(
      PostgresDsn.build(
        scheme="postgresql+asyncpg",
        username=info.data.get("postgres_user"),
        password=info.data.get("postgres_password"),
        host=info.data.get("postgres_host"),
        port=info.data.get("postgres_port"),
        path=f"{info.data.get('postgres_db') or ''}",
      )
    )

  @model_validator(mode="after")
  def validate_production_rules(self) -> "Settings":
    errors = []

    if self.environment.lower() == "production":
      if self.debug:
        errors.append("DEBUG must be False in production")

      if not self.allowed_hosts or self.allowed_hosts == ["*"]:
        errors.append("ALLOWED_HOSTS must be explicitly set in production")

      if not self.cors_allowed_origins or self.cors_allowed_origins == ["*"]:
        errors.append("CORS_ALLOWED_ORIGINS must be explicitly set in production")

    if errors:
      raise ValueError("Configuration validation failed: " + "; ".join(errors))

    return self


@lru_cache
def get_settings() -> Settings:
  return Settings()


settings = get_settings()
