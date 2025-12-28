"""
Smart Hotel Revenue & Occupancy Optimizer
Core Configuration
"""

from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    app_name: str = "Smart Hotel Optimizer"
    app_version: str = "1.0.0"
    debug: bool = True
    
    # Database
    database_url: str = "postgresql+asyncpg://hotel_admin:hotel_secret_2024@localhost:5432/hotel_optimizer"
    
    # Redis
    redis_url: str = "redis://localhost:6379"
    
    # Security
    secret_key: str = "your-super-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    
    # CORS
    cors_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
    # ML Settings
    forecast_days_default: int = 30
    min_historical_data_days: int = 90
    
    # Pricing Settings
    price_adjustment_min: float = 0.7  # -30%
    price_adjustment_max: float = 1.5  # +50%
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
