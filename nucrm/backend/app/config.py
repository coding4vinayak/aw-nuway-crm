"""
nucrm Configuration Settings
Industry-standard configuration management with pydantic-settings
"""
from functools import lru_cache
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    """Application settings with validation"""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # Application
    APP_NAME: str = Field(default="nucrm", description="Application name")
    APP_ENV: str = Field(default="development", description="Environment")
    DEBUG: bool = Field(default=False, description="Debug mode")
    
    # Security
    SECRET_KEY: str = Field(
        default="change-this-secret-key-in-production-min-32-chars",
        description="Secret key for JWT encoding",
        min_length=32
    )
    ALGORITHM: str = Field(default="HS256", description="JWT algorithm")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=15, description="Access token expiry")
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, description="Refresh token expiry")
    
    # Database
    DATABASE_URL: str = Field(
        default="postgresql://nucrm:nucrm_password@localhost:5432/nucrm",
        description="Database connection URL"
    )
    DATABASE_POOL_SIZE: int = Field(default=10, description="DB pool size")
    DATABASE_MAX_OVERFLOW: int = Field(default=20, description="DB max overflow")
    
    # Redis
    REDIS_URL: str = Field(default="redis://localhost:6379/0", description="Redis URL")
    
    # Celery
    CELERY_BROKER_URL: str = Field(default="redis://localhost:6379/1", description="Celery broker")
    CELERY_RESULT_BACKEND: str = Field(default="redis://localhost:6379/2", description="Celery backend")
    
    # Email
    SMTP_HOST: str = Field(default="smtp.gmail.com", description="SMTP host")
    SMTP_PORT: int = Field(default=587, description="SMTP port")
    SMTP_USER: Optional[str] = Field(default=None, description="SMTP username")
    SMTP_PASSWORD: Optional[str] = Field(default=None, description="SMTP password")
    SMTP_FROM_EMAIL: str = Field(default="noreply@nucrm.com", description="From email")
    SMTP_USE_TLS: bool = Field(default=True, description="Use TLS for SMTP")
    
    # Security Settings
    PASSWORD_MIN_LENGTH: int = Field(default=8, description="Minimum password length")
    PASSWORD_REQUIRE_SPECIAL: bool = Field(default=True, description="Require special chars")
    PASSWORD_REQUIRE_NUMBER: bool = Field(default=True, description="Require numbers")
    SESSION_TIMEOUT_MINUTES: int = Field(default=60, description="Session timeout")
    MAX_LOGIN_ATTEMPTS: int = Field(default=5, description="Max login attempts")
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = Field(default=100, description="Rate limit per minute")
    
    # CORS
    CORS_ORIGINS: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8000"],
        description="Allowed CORS origins"
    )
    
    # File Upload
    MAX_UPLOAD_SIZE_MB: int = Field(default=10, description="Max upload size in MB")
    ALLOWED_EXTENSIONS: List[str] = Field(
        default=["csv", "xlsx", "xls", "vcf", "pdf", "jpg", "png"],
        description="Allowed file extensions"
    )
    
    # Pagination
    DEFAULT_PAGE_SIZE: int = Field(default=20, description="Default page size")
    MAX_PAGE_SIZE: int = Field(default=100, description="Max page size")
    
    @property
    def is_development(self) -> bool:
        """Check if running in development"""
        return self.APP_ENV == "development"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production"""
        return self.APP_ENV == "production"
    
    @property
    def is_testing(self) -> bool:
        """Check if running in testing mode"""
        return self.APP_ENV == "testing"


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance
    Using lru_cache ensures we only load settings once
    """
    return Settings()


# Global settings instance
settings = get_settings()
