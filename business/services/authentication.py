"""
Authentication Service
"""

import hashlib
import secrets
from sqlalchemy.orm import Session
from database.repositories.settings_repository import SettingsRepository


class Authentication:
    """Handle user authentication"""

    def __init__(self, session: Session):
        self.session = session
        self.settings_repo = SettingsRepository(session)

    def hash_password(self, password: str, salt: str = None) -> tuple:
        """Hash password with salt"""
        if salt is None:
            salt = secrets.token_hex(16)

        hashed = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100000)
        return hashed.hex(), salt

    def verify_password(self, password: str, stored_hash: str, salt: str) -> bool:
        """Verify password against stored hash"""
        hashed, _ = self.hash_password(password, salt)
        return hashed == stored_hash

    def set_admin_password(self, password: str):
        """Set the admin password"""
        hashed, salt = self.hash_password(password)
        self.settings_repo.set("admin_password_hash", hashed)
        self.settings_repo.set("admin_password_salt", salt)

    def verify_admin_password(self, password: str) -> bool:
        """Verify admin password"""
        stored_hash = self.settings_repo.get("admin_password_hash")
        salt = self.settings_repo.get("admin_password_salt")

        if not stored_hash or not salt:
            return False

        return self.verify_password(password, stored_hash, salt)

    def is_first_time_setup(self) -> bool:
        """Check if this is first time setup (no admin password set)"""
        return self.settings_repo.get("admin_password_hash") is None
