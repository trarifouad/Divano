"""
Reservation Repository - Data Access Layer
"""

from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session, joinedload
from database.models import Reservation, ReservationItem, Piece, Client
from config.enums import ReservationStatus


class ReservationRepository:
    """Handle all database operations for reservations"""

    def __init__(self, session: Session):
        self.session = session

    def create(self, reservation: Reservation) -> Reservation:
        """Create a new reservation"""
        self.session.add(reservation)
        self.session.flush()
        return reservation

    def _base_query(self):
        return (
            self.session.query(Reservation)
            .options(
                joinedload(Reservation.client),
                joinedload(Reservation.reservation_items).joinedload(ReservationItem.piece).joinedload(Piece.series),
                joinedload(Reservation.payments)
            )
        )

    def get_by_id(self, reservation_id: int) -> Optional[Reservation]:
        """Get reservation by ID"""
        return (
            self._base_query()
            .filter(Reservation.id == reservation_id)
            .first()
        )

    def get_all(self) -> List[Reservation]:
        """Get all reservations"""
        return self._base_query().all()

    def get_by_client(self, client_id: int) -> List[Reservation]:
        """Get all reservations for a client"""
        return (
            self._base_query()
            .filter(Reservation.client_id == client_id)
            .all()
        )

    def get_by_status(self, status: ReservationStatus) -> List[Reservation]:
        """Get reservations by status"""
        return (
            self._base_query().filter(Reservation.status == status).all()
        )

    def get_active_reservations(self) -> List[Reservation]:
        """Get active reservations"""
        return (
            self._base_query()
            .filter(Reservation.status.in_([ReservationStatus.CONFIRMED, ReservationStatus.PICKED_UP]))
            .all()
        )

    def get_overlapping_reservations(
        self, start_date: datetime, end_date: datetime, exclude_id: int = None
    ) -> List[Reservation]:
        """Get reservations that overlap with given date range"""
        query = self._base_query().filter(
            Reservation.status.in_([ReservationStatus.PENDING, ReservationStatus.CONFIRMED, ReservationStatus.PICKED_UP]),
            Reservation.start_date < end_date,
            Reservation.end_date > start_date,
        )
        if exclude_id:
            query = query.filter(Reservation.id != exclude_id)
        return query.all()

    def update(self, reservation: Reservation) -> Reservation:
        """Update reservation"""
        self.session.flush()
        return reservation

    def delete(self, reservation_id: int) -> bool:
        """Delete reservation"""
        reservation = self.get_by_id(reservation_id)
        if reservation:
            self.session.delete(reservation)
            self.session.flush()
            return True
        return False
