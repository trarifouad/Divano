from sqlalchemy import (
    Column,
    Integer,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import relationship

from .base import Base


# ──────────────────────────────────────────────
#  RESERVATION_ITEM  (table de jonction N:M)
# ──────────────────────────────────────────────
class ReservationItem(Base):
    """Table de jonction Reservation ↔ Piece (many-to-many)

    Contrainte : même pièce ne peut pas apparaître 2x dans la même réservation.
    Contrainte métier (non SQL) : pas de chevauchement de dates pour la même pièce.
    """

    __tablename__ = "reservation_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    reservation_id = Column(
        Integer, ForeignKey("reservations.id"), nullable=False, index=True
    )
    piece_id = Column(Integer, ForeignKey("pieces.id"), nullable=False, index=True)
    added_at = Column(DateTime, server_default=func.now())

    # ── Contraintes ──
    __table_args__ = (
        UniqueConstraint("reservation_id", "piece_id", name="uq_reservation_item"),
    )

    # ── Relations ──
    reservation = relationship("Reservation", back_populates="reservation_items")
    piece = relationship("Piece", back_populates="reservation_items")

    def __repr__(self) -> str:
        return (
            f"<ReservationItem(id={self.id}, reservation={self.reservation_id}, "
            f"piece={self.piece_id})>"
        )
