from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    func,
)
from sqlalchemy.orm import relationship

from .base import Base


# ──────────────────────────────────────────────
#  CLEANING QUEUE
# ──────────────────────────────────────────────
class CleaningQueue(Base):
    """File d'attente de nettoyage

    Workflow automatique :
        1. Auto-ajout quand reservation.status = 'returned'
        2. expected_ready_time = start_time + cleaning_duration_hours (défaut 24h)
        3. Auto-complete (lazy) : quand NOW() >= expected_ready_time → completed = True
        4. Overrides manuels : marquer prêt, étendre, marquer endommagé

    Contrainte : une seule entrée active (completed=False) par pièce
    """

    __tablename__ = "cleaning_queue"

    id = Column(Integer, primary_key=True, autoincrement=True)
    piece_id = Column(Integer, ForeignKey("pieces.id"), nullable=False, index=True)
    start_time = Column(DateTime, server_default=func.now(), nullable=False)
    expected_ready_time = Column(DateTime, nullable=False)
    completed = Column(Boolean, default=False, nullable=False)
    notes = Column(String(500), nullable=True)
    actual_completion_time = Column(DateTime, nullable=True)

    # ── Relations ──
    piece = relationship("Piece", back_populates="cleaning_queue")

    # ── Helpers ──
    def is_ready(self) -> bool:
        """True si le temps attendu est dépassé."""
        if self.completed:
            return True
        return datetime.now(timezone.utc) >= self.expected_ready_time

    def check_and_auto_complete(self) -> bool:
        """Auto-complete si le temps est écoulé. Retourne True si complété."""
        if not self.completed and self.is_ready():
            self.completed = True
            self.actual_completion_time = datetime.now(timezone.utc)
            return True
        return False

    def mark_ready_early(self) -> None:
        """Marquer le nettoyage comme terminé manuellement."""
        self.completed = True
        self.actual_completion_time = datetime.now(timezone.utc)

    def mark_damaged(self, damage_notes: str) -> None:
        """Marquer la pièce comme endommagée pendant le nettoyage."""
        self.completed = True
        self.actual_completion_time = datetime.now(timezone.utc)
        self.notes = f"[DAMAGED] {damage_notes}" if damage_notes else "[DAMAGED]"
        if self.piece:
            self.piece.condition = "damaged"

    def __repr__(self) -> str:
        status = "DONE" if self.completed else "ACTIVE"
        return (
            f"<CleaningQueue(id={self.id}, piece={self.piece_id}, " f"status={status})>"
        )
