"""
Refund Policy Service
"""

from datetime import datetime, timedelta
from config.settings import Settings


class RefundPolicy:
    """Handle refund policy logic"""

    @staticmethod
    def is_refundable(
        reservation_date: datetime, cancellation_date: datetime = None
    ) -> bool:
        """Check if a reservation is eligible for refund"""
        if cancellation_date is None:
            cancellation_date = datetime.utcnow()

        days_since_reservation = (cancellation_date - reservation_date).days

        return days_since_reservation <= Settings.REFUND_POLICY_DAYS

    @staticmethod
    def calculate_refund_amount(
        total_price: float,
        reservation_date: datetime,
        cancellation_date: datetime = None,
    ) -> float:
        """
        Calculate refund amount based on policy
        - Full refund if within refund policy days
        - 50% refund if within double the policy days
        - No refund after that
        """
        if cancellation_date is None:
            cancellation_date = datetime.utcnow()

        days_since_reservation = (cancellation_date - reservation_date).days

        if days_since_reservation <= Settings.REFUND_POLICY_DAYS:
            return total_price  # Full refund
        elif days_since_reservation <= Settings.REFUND_POLICY_DAYS * 2:
            return total_price * 0.5  # 50% refund
        else:
            return 0.0  # No refund

    @staticmethod
    def get_refund_info(reservation_date: datetime, total_price: float) -> dict:
        """Get detailed refund information"""
        now = datetime.utcnow()
        refund_amount = RefundPolicy.calculate_refund_amount(
            total_price, reservation_date, now
        )
        is_refundable = refund_amount > 0

        return {
            "is_refundable": is_refundable,
            "refund_amount": refund_amount,
            "refund_percentage": (
                (refund_amount / total_price * 100) if total_price > 0 else 0
            ),
            "days_since_reservation": (now - reservation_date).days,
            "policy_days": Settings.REFUND_POLICY_DAYS,
        }
