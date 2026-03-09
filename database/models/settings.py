from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    Text,
    func,
)

from .base import Base


# ──────────────────────────────────────────────
#  SETTINGS
# ──────────────────────────────────────────────
class Settings(Base):
    """Paramètres applicatifs (clé/valeur)

    Toutes les valeurs sont stockées comme strings et parsées via data_type.
    """

    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String(100), unique=True, nullable=False)
    value = Column(Text, nullable=True)
    data_type = Column(
        String(20), nullable=False, default="string"
    )  # string, int, boolean, json
    description = Column(String(500), nullable=True)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # ── Helpers ──
    def get_value_as_int(self) -> int:
        return int(self.value) if self.value else 0

    def get_value_as_boolean(self) -> bool:
        return self.value.lower() in ("true", "1", "yes") if self.value else False

    def get_value_as_string(self) -> str:
        return self.value or ""

    def set_value(self, new_value) -> None:
        self.value = str(new_value)

    def __repr__(self) -> str:
        return f"<Settings(key='{self.key}', value='{self.value}')>"
