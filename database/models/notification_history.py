from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    Text,
    ForeignKey,
    func,
)
from sqlalchemy.orm import relationship

from .base import Base


# ──────────────────────────────────────────────
#  NOTIFICATION HISTORY
# ──────────────────────────────────────────────
class NotificationHistory(Base):
    """Historique des actions sur les notifications

    Enregistre chaque action (READ, DISMISSED, ACTIONED, SNOOZED)
    avec un timestamp pour l'audit trail complet.

    Utile pour :
        - Analytics : temps moyen de réaction aux notifications critiques
        - Audit : qui a fait quoi et quand
    """

    __tablename__ = "notification_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    notification_id = Column(
        Integer, ForeignKey("notifications.id"), nullable=False, index=True
    )

    # ── Action Details ──
    action_type = Column(String(20), nullable=False)  # ActionType enum
    action_details = Column(Text, nullable=True)

    # ── Timing ──
    action_timestamp = Column(DateTime, server_default=func.now())

    # ── Relations ──
    notification = relationship("Notification", back_populates="history")

    # ── Methods ──
    def get_time_to_action(self) -> int:
        """Temps en secondes entre la création de la notification et l'action."""
        if self.notification and self.notification.created_at:
            delta = self.action_timestamp - self.notification.created_at
            return int(delta.total_seconds())
        return 0

    def __repr__(self) -> str:
        return (
            f"<NotificationHistory(id={self.id}, notification={self.notification_id}, "
            f"action='{self.action_type}')>"
        )
