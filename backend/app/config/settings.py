import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # API Configuration
    anthropic_api_key: str
    app_name: str = "AI-Powered PDF Document Analyzer"
    debug: bool = False
    
    # Database Configuration
    database_url: str = "postgresql+asyncpg://user:password@localhost/ai_document_analyzer"
    database_echo: bool = False  # Set to True for SQL query logging
    
    # File Configuration
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    upload_directory: str = "./uploads"
    cache_directory: str = "./cache"
    allowed_file_types: list[str] = ["application/pdf"]
    
    # Logging Configuration
    log_directory: str = "./logs"
    enable_context_logging: bool = True
    log_level: str = "INFO"  # DEBUG, INFO, WARNING, ERROR
    max_log_file_size: int = 50 * 1024 * 1024  # 50MB
    max_log_files: int = 10  # Keep 10 rotated log files
    
    # CORS Configuration
    allowed_origins: list[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    # Anthropic Configuration
    anthropic_model: str = "claude-sonnet-4-20250514"
    max_tokens: int = 8192
    temperature: float = 0.1
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    return settings 