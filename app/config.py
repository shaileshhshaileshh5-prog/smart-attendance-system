"""Application configuration."""
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """App settings from environment or defaults."""

    # App
    APP_NAME: str = "Smart Attendance System"
    DEBUG: bool = False

    # Database
    DATABASE_URL: str = "sqlite:///./attendance.db"

    # Face recognition
    FACE_MATCH_TOLERANCE: float = 0.5  # Lower = stricter (0.4-0.6 typical)
    FACE_ENCODING_MODEL: str = "small"  # "small" or "large"

    # Email (optional - for report delivery)
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = ""
    EMAIL_ENABLED: bool = False

    # Paths
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    UPLOAD_DIR: Path = Path(__file__).resolve().parent.parent / "uploads"
    REPORTS_DIR: Path = Path(__file__).resolve().parent.parent / "reports"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()

# Ensure directories exist
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
settings.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
