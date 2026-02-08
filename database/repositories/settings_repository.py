"""
Settings Repository - Data Access Layer
"""

from typing import Optional
from sqlalchemy.orm import Session
from database.models import Settings


class SettingsRepository:
    """Handle all database operations for application settings"""

    def __init__(self, session: Session):
        self.session = session

    def get(self, key: str) -> Optional[str]:
        """Get setting value by key"""
        setting = self.session.query(Settings).filter(Settings.key == key).first()
        return setting.value if setting else None

    def set(self, key: str, value: str) -> Settings:
        """Set or update a setting"""
        setting = self.session.query(Settings).filter(Settings.key == key).first()
        if setting:
            setting.value = value
        else:
            setting = Settings(key=key, value=value)
            self.session.add(setting)
        self.session.flush()
        return setting

    def delete(self, key: str) -> bool:
        """Delete a setting"""
        setting = self.session.query(Settings).filter(Settings.key == key).first()
        if setting:
            self.session.delete(setting)
            self.session.flush()
            return True
        return False

    def get_all(self) -> dict:
        """Get all settings as a dictionary"""
        settings = self.session.query(Settings).all()
        return {s.key: s.value for s in settings}
