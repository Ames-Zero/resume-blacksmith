from pydantic_settings import BaseSettings
from functools import lru_cache
import os


class Settings(BaseSettings):
    """Application configuration loaded from environment variables"""

    # API Configuration
    api_title: str = "Resume Blacksmith API"
    api_version: str = "0.1.0"
    api_description: str = (
        "API for managing resume content library and generating tailored PDFs"
    )

    # Security
    admin_password: str = os.getenv("ADMIN_PASSWORD", "changeme")
    secret_key: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")

    # Database
    mongodb_uri: str = os.getenv(
        "MONGODB_URI", "mongodb://localhost:27017/resume-blacksmith"
    )
    mongodb_database: str = "resume-blacksmith"

    # CORS
    cors_origins: list = ["http://localhost:5173", "http://localhost:3000"]

    # File upload
    max_upload_size: int = 5 * 1024 * 1024  # 5MB
    temp_dir: str = "/tmp"

    # LaTeX
    pdflatex_timeout: int = 30  # seconds

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
