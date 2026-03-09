from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    Text,
    Index,  
    Enum,
    func,
)
from sqlalchemy.orm import relationship

from config.enums import NotificationPriority, NotificationType
from .base import Base


# ──────────────────────────────────────────────
#  NOTIFICATION
# ──────────────────────────────────────────────
class Notification(Base):
    """Notification individuelle

    Catégories :
        - CRITICAL : Toujours affiché, bypass quiet hours
        - IMPORTANT : Haute priorité, peut être snooze
        - INFO : Basse priorité, peut être désactivé

    Liaison polymorphe :
        related_entity_type + related_entity_id permettent de lier
        la notification à n'importe quelle entité (Client, Reservation, Piece, Payment)

    Quick actions :
        JSON array d'actions rapides : ["call_client", "extend_reservation"]
        Permet des boutons d'action directe dans l'UI
    """

    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)

    # ── Categorization ──
    category = Column(
        Enum(NotificationPriority), nullable=False
    )  # NotificationPriority enum
    type = Column(Enum(NotificationType), nullable=False)  # NotificationType enum
    priority = Column(Integer, default=3, nullable=False)  # 1-5 (1 = highest)

    # ── Content ──
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    details = Column(Text, nullable=True)  # JSON string for additional data

    # ── Polymorphic Linking ──
    related_entity_type = Column(
        String(50), nullable=True
    )  # 'client', 'reservation', etc.
    related_entity_id = Column(Integer, nullable=True)

    # ── State ──
    is_read = Column(Boolean, default=False, nullable=False)
    is_dismissed = Column(Boolean, default=False, nullable=False)
    is_actioned = Column(Boolean, default=False, nullable=False)

    # ── Actions ──
    action_url = Column(String(500), nullable=True)
    quick_actions = Column(Text, nullable=True)  # JSON string

    # ── Timing ──
    created_at = Column(DateTime, server_default=func.now())
    read_at = Column(DateTime, nullable=True)
    dismissed_at = Column(DateTime, nullable=True)
    expires_at = Column(DateTime, nullable=True)

    # ── Indexes ──
    __table_args__ = (
        Index("ix_notification_category", "category"),
        Index("ix_notification_type", "type"),
        Index("ix_notification_is_read", "is_read"),
        Index("ix_notification_entity", "related_entity_type", "related_entity_id"),
    )

    # ── Relations ──
    history = relationship(
        "NotificationHistory",
        back_populates="notification",
        cascade="all, delete-orphan",
        order_by="desc(NotificationHistory.action_timestamp)",
        lazy="select",
    )

    # ── Methods ──
    def mark_as_read(self) -> None:
        """Marquer la notification comme lue."""
        self.is_read = True
        self.read_at = datetime.now(timezone.utc)

    def dismiss(self) -> None:
        """Rejeter la notification."""
        self.is_dismissed = True
        self.dismissed_at = datetime.now(timezone.utc)

    def is_expired(self) -> bool:
        """True si la notification a expiré."""
        if self.expires_at is None:
            return False
        return datetime.now(timezone.utc) >= self.expires_at

    def should_show_desktop(self) -> bool:
        """Détermine si la notification doit être affichée en desktop."""
        return self.category in ("critical", "important") and not self.is_dismissed

    def should_play_sound(self) -> bool:
        """Détermine si la notification doit jouer un son."""
        return self.category == "critical" and not self.is_read

    def __repr__(self) -> str:
        read = "READ" if self.is_read else "UNREAD"
        return (
            f"<Notification(id={self.id}, type='{self.type}', "
            f"category='{self.category}', {read})>"
        )
