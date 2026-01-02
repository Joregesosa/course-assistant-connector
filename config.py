"""
Configuration management for the Course Assistant API.

This module centralizes all configuration settings, loading them from
environment variables with sensible defaults.
"""

import os
from typing import Optional
from functools import lru_cache
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """
    Application settings loaded from environment variables.
    
    This class provides centralized access to all configuration values
    needed by the application, with type hints and default values.
    """

    # Application settings
    APP_NAME: str = "Course Assistant API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Server settings
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    
    # External API settings
    COURSES_API_URL: str = os.getenv("CoursesApiUrl", "")
    API_TIMEOUT: int = int(os.getenv("API_TIMEOUT", "5"))
    
    # Redis cache settings
    REDIS_HOST: str = os.getenv("AzureForRedisHost", "")
    REDIS_PORT: int = int(os.getenv("AzureForRedisPort", "6380"))
    REDIS_PASSWORD: str = os.getenv("AzureForRedisPassword", "")
    REDIS_SSL: bool = os.getenv("REDIS_SSL", "True").lower() == "true"
    REDIS_CACHE_EXPIRATION: int = int(os.getenv("REDIS_CACHE_EXPIRATION", "1800"))
    
    # Logging settings
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # CORS settings
    CORS_ORIGINS: list = os.getenv(
        "CORS_ORIGINS", 
        "*"
    ).split(",")
    
    def validate(self) -> bool:
        """
        Validate that all required configuration values are set.
        
        Returns:
            True if configuration is valid, False otherwise.
        """
        required_fields = [
            ("CoursesApiUrl", self.COURSES_API_URL),
            ("AzureForRedisHost", self.REDIS_HOST),
            ("AzureForRedisPassword", self.REDIS_PASSWORD),
        ]
        
        missing_fields = []
        for field_name, field_value in required_fields:
            if not field_value:
                missing_fields.append(field_name)
        
        if missing_fields:
            print(f"Missing required configuration: {', '.join(missing_fields)}")
            print(f"Please set these environment variables in your .env file")
            return False
        
        return True
    
    def get_redis_url(self) -> str:
        """
        Construct Redis connection URL.
        
        Returns:
            Redis connection URL string.
        """
        protocol = "rediss" if self.REDIS_SSL else "redis"
        return f"{protocol}://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}"


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached application settings instance.
    
    This function uses LRU cache to ensure only one Settings instance
    is created and reused throughout the application lifecycle.
    
    Returns:
        Settings instance with current configuration.
    """
    return Settings()
