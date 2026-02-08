"""
Payment Manager - Orchestrate payment workflows
"""

from datetime import datetime
from sqlalchemy.orm import Session
from database.repositories.payment_repository import PaymentRepository
from database.repositories.reservation_repository import ReservationRepository
from database.models import Payment


class PaymentManager:
    """Manage payment operations"""

    def __init__(self, session: Session):
        self.session = session
        self.payment_repo = PaymentRepository(session)
        self.reservation_repo = ReservationRepository(session)

    def record_payment(
        self, reservation_id: int, amount: float, payment_method: str, notes: str = None
    ) -> Payment:
        """Record a payment for a reservation"""
        reservation = self.reservation_repo.get_by_id(reservation_id)
        if not reservation:
            raise ValueError(f"Reservation {reservation_id} not found")

        payment = Payment(
            reservation_id=reservation_id,
            amount=amount,
            payment_method=payment_method,
            notes=notes,
        )

        return self.payment_repo.create(payment)

    def record_refund(
        self, reservation_id: int, amount: float, payment_method: str, notes: str = None
    ) -> Payment:
        """Record a refund"""
        refund = Payment(
            reservation_id=reservation_id,
            amount=amount,
            payment_method=payment_method,
            is_refund=True,
            notes=notes,
        )

        return self.payment_repo.create(refund)

    def get_payment_status(self, reservation_id: int) -> dict:
        """Get payment status for a reservation"""
        reservation = self.reservation_repo.get_by_id(reservation_id)
        if not reservation:
            raise ValueError(f"Reservation {reservation_id} not found")

        total_paid = self.payment_repo.get_total_paid(reservation_id)
        balance = reservation.total_price - total_paid

        if balance <= 0:
            status = "paid"
        elif total_paid > 0:
            status = "partial"
        else:
            status = "pending"

        return {
            "total_price": reservation.total_price,
            "total_paid": total_paid,
            "balance": balance,
            "status": status,
            "payments": self.payment_repo.get_by_reservation(reservation_id),
        }
