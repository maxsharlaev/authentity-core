"""
Application configuration.
"""
from typing import List, Optional
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings."""
    # Database
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "sso_db"

    # Redis
    REDIS_ENABLED: bool = True  # Enable/disable Redis (if False, caching will be disabled)
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0

    # JWT
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    SSO_SERVICE_URL: str = "http://localhost:8000"  # SSO service URL for JWT issuer claim

    # Token settings
    TOKEN_EXPIRE_HOURS: int = 24
    USER_KEY_EXPIRE_HOURS: int = 24
    
    # Cache settings
    CACHE_ENABLED: bool = True
    CACHE_TOKEN_TTL: int = 3600  # 1 hour for token cache
    CACHE_PERMISSION_TTL: int = 300  # 5 minutes for permission cache

    # Master key from environment (required)
    MASTER_KEY: str  # Stored in .env, NOT in database

    # Internal API IP whitelist
    INTERNAL_API_ALLOWED_IPS: List[str] = []  # Additional IPs (e.g., ["203.0.113.0", "198.51.100.0"])

    # Auth providers
    AUTH_DEFAULT_PROVIDER: str = "password"
    AUTH_OAUTH_DEFAULT_PROVIDER: str = "google"

    # External auth
    EXTERNAL_AUTH_URL: Optional[str] = None
    EXTERNAL_AUTH_CALLBACK_URL: Optional[str] = None
    EXTERNAL_AUTH_ALLOWED_IPS: List[str] = []  # IP whitelist for External callbacks
    AUTH_VERIFICATION_TTL: int = 300  # 5 minutes default

    # 2FA
    AUTH_2FA_URL: Optional[str] = None
    AUTH_2FA_ENABLED: bool = False
    AUTH_2FA_CALLBACK_URL: Optional[str] = None

    # Quotas
    AUTH_QUOTA_PENDING_MAX: int = 100  # Global max pending requests
    AUTH_QUOTA_TOKENS_PER_HOUR: int = 3  # Max tokens per user per hour
    AUTH_QUOTA_TOKEN_REQUEST_SECONDS: int = 60  # Min seconds between token requests (per user)

    class Config:
        env_file = ".env"
        case_sensitive = True

    @property
    def database_url(self) -> str:
        """URL for PostgreSQL connection (synchronous, for Alembic)."""
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    @property
    def async_database_url(self) -> str:
        """URL for asynchronous PostgreSQL connection."""
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    @property
    def redis_url(self) -> str:
        """URL for Redis connection."""
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"


@lru_cache()
def get_settings() -> Settings:
    """Get settings (cached)."""
    return Settings()
