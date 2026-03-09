"""
Business Settings and Configuration
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application settings loaded from environment variables"""

    # Database
    DATABASE_PATH = os.getenv("DATABASE_PATH", "data/database/costume_rental.db")
    DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DATABASE_PATH}")

    # Application
    APP_NAME = os.getenv("APP_NAME", "Costume Rental System")
    APP_VERSION = os.getenv("APP_VERSION", "1.0.0")

    # Security
    SECRET_KEY = os.getenv("SECRET_KEY", "default-secret-key-change-me")

    # Backup
    BACKUP_PATH = os.getenv("BACKUP_PATH", "data/backups/")
    AUTO_BACKUP_ENABLED = os.getenv("AUTO_BACKUP_ENABLED", "true").lower() == "true"
    BACKUP_RETENTION_DAYS = int(os.getenv("BACKUP_RETENTION_DAYS", "30"))

    # Photos
    PHOTO_PATH = os.getenv("PHOTO_PATH", "data/photos/")
    MAX_PHOTO_SIZE_MB = int(os.getenv("MAX_PHOTO_SIZE_MB", "5"))

    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_PATH = os.getenv("LOG_PATH", "data/logs/app.log")

    # Business Rules
    DEFAULT_RENTAL_DURATION_DAYS = 3
    LATE_RETURN_GRACE_PERIOD_HOURS = 24
    REFUND_POLICY_DAYS = 7

    @classmethod
    def ensure_directories(cls):
        """Ensure all required directories exist"""
        directories = [
            Path(cls.DATABASE_PATH).parent,
            Path(cls.BACKUP_PATH),
            Path(cls.PHOTO_PATH),
            Path(cls.LOG_PATH).parent,
        ]
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
