from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration loaded from environment variables"""

    # API Configuration
    api_title: str = "Resume Blacksmith API"
    api_version: str = "0.1.0"
    api_description: str = (
        "API for managing resume content library and generating tailored PDFs"
    )

    # Security
    admin_password_hash: str = os.getenv("ADMIN_PASSWORD_HASH", "")
    secret_key: str = os.getenv("SECRET_KEY", "")
    auth_token_ttl_seconds: int = 8 * 60 * 60
    admin_password_hash: str = ""
    secret_key: str = ""

    # Database
    mongodb_uri: str = "mongodb://localhost:27017/resume-blacksmith"
    mongodb_database: str = "resume-blacksmith"

    # CORS
    cors_origins: str = os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://localhost:3000"
    )

    @property
    def cors_origin_list(self) -> list[str]:
        """Return configured CORS origins as a normalized list."""
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    @property
    def cors_origin_list(self) -> list[str]:
        return [
            origin.strip() for origin in self.cors_origins.split(",") if origin.strip()
        ]

    # File upload
    max_upload_size: int = 5 * 1024 * 1024  # 5MB
    temp_dir: str = "/tmp"

    # LaTeX
    pdflatex_timeout: int = 30  # seconds

    class Config:
        env_file = ".env"
        case_sensitive = False
        # Ignore removed legacy settings such as ADMIN_PASSWORD during migration.
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
