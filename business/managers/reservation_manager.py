"""
Reservation Manager - Orchestrate reservation workflows
"""

from datetime import datetime
from sqlalchemy.orm import Session
from database.repositories.reservation_repository import ReservationRepository
from database.repositories.piece_repository import PieceRepository
from database.models import Reservation, ReservationPiece
from business.services.availability_checker import AvailabilityChecker


class ReservationManager:
    """Manage reservation operations"""

    def __init__(self, session: Session):
        self.session = session
        self.reservation_repo = ReservationRepository(session)
        self.piece_repo = PieceRepository(session)
        self.availability_checker = AvailabilityChecker(session)

    def create_reservation(
        self,
        client_id: int,
        start_date: datetime,
        end_date: datetime,
        piece_ids: list,
        total_price: float,
        **kwargs,
    ) -> Reservation:
        """Create a new reservation with availability checking"""
        # Check piece availability
        conflicts = self.availability_checker.check_pieces_availability(
            piece_ids, start_date, end_date
        )

        if conflicts:
            raise ValueError(f"Pieces not available: {conflicts}")

        # Create reservation
        reservation = Reservation(
            client_id=client_id,
            start_date=start_date,
            end_date=end_date,
            total_price=total_price,
            **kwargs,
        )
        reservation = self.reservation_repo.create(reservation)

        # Add pieces to reservation
        for piece_id in piece_ids:
            piece = self.piece_repo.get_by_id(piece_id)
            res_piece = ReservationPiece(
                reservation_id=reservation.id,
                piece_id=piece_id,
                rental_price=piece.series.base_price,
            )
            self.session.add(res_piece)

        self.session.flush()
        return reservation

    def extend_reservation(
        self, reservation_id: int, new_end_date: datetime
    ) -> Reservation:
        """Extend a reservation's end date"""
        reservation = self.reservation_repo.get_by_id(reservation_id)
        if not reservation:
            raise ValueError(f"Reservation {reservation_id} not found")

        # Check if extension is possible
        piece_ids = [rp.piece_id for rp in reservation.reservation_pieces]
        conflicts = self.availability_checker.check_pieces_availability(
            piece_ids,
            reservation.end_date,
            new_end_date,
            exclude_reservation_id=reservation_id,
        )

        if conflicts:
            raise ValueError(f"Cannot extend: pieces not available")

        reservation.end_date = new_end_date
        return self.reservation_repo.update(reservation)

    def complete_reservation(
        self, reservation_id: int, actual_return_date: datetime = None
    ):
        """Mark reservation as completed"""
        reservation = self.reservation_repo.get_by_id(reservation_id)
        if not reservation:
            raise ValueError(f"Reservation {reservation_id} not found")

        reservation.status = "completed"
        reservation.actual_return_date = actual_return_date or datetime.utcnow()
        return self.reservation_repo.update(reservation)
