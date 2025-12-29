"""Application configuration using Pydantic Settings."""
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # Google Gemini API
    gemini_api_key: str
    gemini_image_model: str = "gemini-3-pro-image-preview"
    
    # Database
    database_url: str
    
    # Redis & Celery
    redis_url: str
    celery_broker_url: str
    celery_result_backend: str
    
    # Object Storage
    storage_endpoint: str
    storage_bucket: str
    storage_access_key_id: str
    storage_secret_access_key: str
    storage_public_base_url: str
    
    # Application Configuration
    env: str = "dev"
    api_base_url: str = "http://localhost:8000"
    frontend_origin: str = "http://localhost:3000"
    
    # Optional: Meta Llama API
    llama_api_key: Optional[str] = None
    
    # Optional: Observability
    sentry_dsn: Optional[str] = None
    log_level: str = "INFO"
    
    # Optional: Rate Limiting & Security
    rate_limit_per_minute: int = 60
    max_upload_size_mb: int = 10
    max_shots_per_project: int = 12
    
    def validate_required(self) -> None:
        """Validate that all required settings are present."""
        required_fields = [
            "gemini_api_key",
            "database_url",
            "redis_url",
            "celery_broker_url",
            "celery_result_backend",
            "storage_endpoint",
            "storage_bucket",
            "storage_access_key_id",
            "storage_secret_access_key",
            "storage_public_base_url",
        ]
        
        missing = []
        for field in required_fields:
            value = getattr(self, field, None)
            if not value or value.startswith("your_") or value.startswith("https://your-"):
                # Convert snake_case to UPPER_SNAKE_CASE for env var names
                env_var_name = field.upper()
                missing.append(env_var_name)
        
        if missing:
            raise ValueError(
                f"Missing or invalid required environment variables: {', '.join(missing)}\n"
                f"Please check your .env file and ensure all required variables are set."
            )


# Global settings instance
settings = Settings()

# Validate on import (will raise if required vars are missing)
try:
    settings.validate_required()
except ValueError as e:
    import sys
    print(f"Configuration Error: {e}", file=sys.stderr)
    if settings.env == "dev":
        print("Warning: Some required environment variables are missing or have placeholder values.", file=sys.stderr)
        print("The application may not work correctly until these are configured.", file=sys.stderr)

