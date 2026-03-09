from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    Date,
    ForeignKey,
    CheckConstraint,
    Enum,
    func,
)
from sqlalchemy.orm import relationship

from config.enums import ReservationStatus
from .base import Base


# ──────────────────────────────────────────────
#  RESERVATION
# ──────────────────────────────────────────────
class Reservation(Base):
    """Réservation / Location

    Cycle de vie (v3.2) :
    PENDING → CONFIRMED → PICKED_UP → RETURNED → CLEANING → COMPLETED
        ↓
    CANCELLED  (depuis PENDING ou CONFIRMED)

    Quand status = RETURNED :
        → Auto-ajout de toutes les pièces dans CleaningQueue
    Quand status = CLEANING :
        → Pièces en cours de nettoyage
    Quand status = COMPLETED :
        → Nettoyage terminé, cycle fini
    """

    __tablename__ = "reservations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False, index=True)
    created_by_user_id = Column(
        Integer, ForeignKey("users.id"), nullable=True, index=True
    )
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    total_price = Column(Float, nullable=False)
    status = Column(
        Enum(ReservationStatus),
        nullable=False,
        default=ReservationStatus.PENDING,
        index=True,
    )
    notes = Column(String(1000), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # ── Contraintes ──
    __table_args__ = (
        CheckConstraint("end_date >= start_date", name="ck_reservation_dates"),
        CheckConstraint("total_price > 0", name="ck_reservation_price_positive"),
    )

    # ── Relations ──
    client = relationship("Client", back_populates="reservations")
    created_by_user = relationship("User", back_populates="reservations")

    reservation_items = relationship(
        "ReservationItem",
        back_populates="reservation",
        cascade="all, delete-orphan",
        lazy="joined",
    )

    payments = relationship(
        "Payment",
        back_populates="reservation",
        cascade="all, delete-orphan",
        order_by="Payment.payment_date",
        lazy="select",
    )

    # ── Derived / Computed ──
    @property
    def pieces(self):
        """Raccourci : liste des Piece liées."""
        return [ri.piece for ri in self.reservation_items]

    @property
    def duration_days(self) -> int:
        return (self.end_date - self.start_date).days

    @property
    def total_paid(self) -> float:
        """Somme de tous les paiements (négatifs pour remboursements)."""
        return float(sum(p.amount for p in self.payments))

    @property
    def remaining_balance(self) -> float:
        """Reste à payer."""
        return float(self.total_price) - self.total_paid

    @property
    def payment_status(self) -> str:
        """Statut de paiement calculé dynamiquement."""
        paid = self.total_paid
        price = float(self.total_price)
        if paid <= 0:
            return "unpaid"
        if paid >= price and paid > price:
            return "overpaid"
        if paid >= price:
            return "fully_paid"
        return "partially_paid"

    @property
    def days_late(self) -> int:
        """Nombre de jours de retard (0 si pas en retard)."""
        from datetime import date

        if self.status in ("picked_up",) and self.end_date < date.today():
            return (date.today() - self.end_date).days
        return 0

    @property
    def is_late(self) -> bool:
        """True si le retour est en retard."""
        return self.days_late > 0

    def is_fully_paid(self) -> bool:
        return self.total_paid >= float(self.total_price)

    # ── Status Transitions ──
    def can_cancel(self) -> bool:
        return self.status in ("pending", "confirmed")

    def __repr__(self) -> str:
        return (
            f"<Reservation(id={self.id}, client_id={self.client_id}, "
            f"status='{self.status}', total={self.total_price})>"
        )
