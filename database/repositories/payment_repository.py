"""
Payment Repository - Data Access Layer
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from database.models import Payment


class PaymentRepository:
    """Handle all database operations for payments"""

    def __init__(self, session: Session):
        self.session = session

    def create(self, payment: Payment) -> Payment:
        """Create a new payment"""
        self.session.add(payment)
        self.session.flush()
        return payment

    def get_by_id(self, payment_id: int) -> Optional[Payment]:
        """Get payment by ID"""
        return self.session.query(Payment).filter(Payment.id == payment_id).first()

    def get_all(self) -> List[Payment]:
        """Get all payments"""
        return self.session.query(Payment).all()

    def get_by_reservation(self, reservation_id: int) -> List[Payment]:
        """Get all payments for a reservation"""
        return (
            self.session.query(Payment)
            .filter(Payment.reservation_id == reservation_id)
            .all()
        )

    def get_total_paid(self, reservation_id: int) -> float:
        """Calculate total amount paid for a reservation"""
        payments = self.get_by_reservation(reservation_id)
        return sum(p.amount if not p.is_refund else -p.amount for p in payments)

    def update(self, payment: Payment) -> Payment:
        """Update payment"""
        self.session.flush()
        return payment

    def delete(self, payment_id: int) -> bool:
        """Delete payment"""
        payment = self.get_by_id(payment_id)
        if payment:
            self.session.delete(payment)
            self.session.flush()
            return True
        return False
