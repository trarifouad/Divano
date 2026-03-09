from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    Time,
    Enum,
    func,
)

from config.enums import NotificationType
from .base import Base


# ──────────────────────────────────────────────
#  NOTIFICATION PREFERENCE
# ──────────────────────────────────────────────
class NotificationPreference(Base):
    """Préférence par type de notification

    Chaque type de notification a ses propres paramètres :
        - Activation in-app / desktop / son
        - Heures calmes (quiet hours)
        - Limite de fréquence (max_per_hour)

    Contrainte : une seule préférence par notification_type (UNIQUE)
    """

    __tablename__ = "notification_preferences"

    id = Column(Integer, primary_key=True, autoincrement=True)
    notification_type = Column(
        Enum(NotificationType), unique=True, nullable=False
    )  # NotificationType

    # ── Settings ──
    in_app_enabled = Column(Boolean, default=True, nullable=False)
    desktop_enabled = Column(Boolean, default=True, nullable=False)
    sound_enabled = Column(Boolean, default=False, nullable=False)

    # ── Sound ──
    sound_file = Column(String(500), nullable=True)

    # ── Quiet Hours ──
    quiet_hours_start = Column(Time, nullable=True)
    quiet_hours_end = Column(Time, nullable=True)

    # ── Frequency ──
    max_per_hour = Column(Integer, nullable=True)

    # ── Metadata ──
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # ── Methods ──
    def is_enabled(self) -> bool:
        """True si au moins un canal est activé."""
        return self.in_app_enabled or self.desktop_enabled

    def is_quiet_hours(self, current_time=None) -> bool:
        """Vérifie si on est dans les heures calmes."""
        from datetime import time as time_type

        if self.quiet_hours_start is None or self.quiet_hours_end is None:
            return False
        if current_time is None:
            current_time = datetime.now().time()
        if self.quiet_hours_start <= self.quiet_hours_end:
            return self.quiet_hours_start <= current_time <= self.quiet_hours_end
        else:
            # Overnight quiet hours (e.g., 22:00 - 07:00)
            return (
                current_time >= self.quiet_hours_start
                or current_time <= self.quiet_hours_end
            )

    def can_send_notification(self) -> bool:
        """Vérifie si une notification peut être envoyée maintenant."""
        if not self.is_enabled():
            return False
        if self.is_quiet_hours():
            return False
        return True

    def should_play_sound(self) -> bool:
        """Vérifie si un son doit être joué."""
        return self.sound_enabled and not self.is_quiet_hours()

    def __repr__(self) -> str:
        return (
            f"<NotificationPreference(type='{self.notification_type}', "
            f"in_app={self.in_app_enabled}, desktop={self.desktop_enabled}, "
            f"sound={self.sound_enabled})>"
        )
