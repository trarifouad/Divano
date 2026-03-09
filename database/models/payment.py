from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    ForeignKey,
    Enum,
    func,
)
from sqlalchemy.orm import relationship

from config.enums import PaymentType, PaymentMethod
from .base import Base


# ──────────────────────────────────────────────
#  PAYMENT
# ──────────────────────────────────────────────
class Payment(Base):
    """Enregistrement de paiement

    payment_type : ADVANCE, REMAINING, FULL, REFUND
    payment_method : CASH, MOBILE_TRANSFER, BANK_TRANSFER, CHECK, OTHER
    amount : positif pour paiement, négatif pour remboursement
    """

    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    reservation_id = Column(
        Integer, ForeignKey("reservations.id"), nullable=False, index=True
    )
    amount = Column(Float, nullable=False)
    recorded_by_user_id = Column(
        Integer, ForeignKey("users.id"), nullable=True, index=True
    )

    payment_type = Column(Enum(PaymentType), nullable=False)  # PaymentType enum
    payment_method = Column(Enum(PaymentMethod), nullable=False)  # PaymentMethod enum
    payment_date = Column(DateTime, server_default=func.now())
    notes = Column(String(500), nullable=True)

    # ── Relations ──
    reservation = relationship("Reservation", back_populates="payments")
    recorded_by_user = relationship("User", back_populates="payments")

    # ── Helpers ──
    def is_refund(self) -> bool:
        return self.payment_type == "refund"

    def get_absolute_amount(self) -> float:
        return abs(self.amount)

    def __repr__(self) -> str:
        kind = "REFUND" if self.is_refund() else "PAYMENT"
        return (
            f"<Payment(id={self.id}, {kind}, amount={self.amount}, "
            f"type='{self.payment_type}', method='{self.payment_method}', "
            f"reservation={self.reservation_id})>"
        )
