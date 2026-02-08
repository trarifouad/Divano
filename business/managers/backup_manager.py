"""
Backup Manager - Orchestrate backup workflows
"""

import os
import shutil
import zipfile
from datetime import datetime, timedelta
from pathlib import Path
from config.settings import Settings


class BackupManager:
    """Manage database backups"""

    def __init__(self):
        self.backup_path = Path(Settings.BACKUP_PATH)
        self.db_path = Path(Settings.DATABASE_PATH)
        self.backup_path.mkdir(parents=True, exist_ok=True)

    def create_backup(self) -> str:
        """Create a backup of the database"""
        if not self.db_path.exists():
            raise FileNotFoundError(f"Database not found: {self.db_path}")

        # Generate backup filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"costume_rental_backup_{timestamp}.zip"
        backup_filepath = self.backup_path / backup_filename

        # Create ZIP backup
        with zipfile.ZipFile(backup_filepath, "w", zipfile.ZIP_DEFLATED) as zipf:
            zipf.write(self.db_path, self.db_path.name)

        return str(backup_filepath)

    def restore_backup(self, backup_filepath: str):
        """Restore database from a backup"""
        backup_path = Path(backup_filepath)
        if not backup_path.exists():
            raise FileNotFoundError(f"Backup not found: {backup_filepath}")

        # Extract backup
        with zipfile.ZipFile(backup_path, "r") as zipf:
            zipf.extractall(self.db_path.parent)

    def list_backups(self) -> list:
        """List all available backups"""
        backups = []
        for file in self.backup_path.glob("*.zip"):
            backups.append(
                {
                    "filename": file.name,
                    "path": str(file),
                    "size": file.stat().st_size,
                    "created": datetime.fromtimestamp(file.stat().st_mtime),
                }
            )
        return sorted(backups, key=lambda x: x["created"], reverse=True)

    def cleanup_old_backups(self, retention_days: int = None):
        """Delete backups older than retention period"""
        if retention_days is None:
            retention_days = Settings.BACKUP_RETENTION_DAYS

        cutoff_date = datetime.now() - timedelta(days=retention_days)
        deleted_count = 0

        for file in self.backup_path.glob("*.zip"):
            file_date = datetime.fromtimestamp(file.stat().st_mtime)
            if file_date < cutoff_date:
                file.unlink()
                deleted_count += 1

        return deleted_count
