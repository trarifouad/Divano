"""
Availability Checker Service - Date overlap checks
⭐ CRITICAL SERVICE
"""

from datetime import datetime
from typing import List, Dict
from sqlalchemy.orm import Session
from database.repositories.reservation_repository import ReservationRepository
from database.repositories.piece_repository import PieceRepository


class AvailabilityChecker:
    """Check piece availability for date ranges"""

    def __init__(self, session: Session):
        self.session = session
        self.reservation_repo = ReservationRepository(session)
        self.piece_repo = PieceRepository(session)

    def check_pieces_availability(
        self,
        piece_ids: List[int],
        start_date: datetime,
        end_date: datetime,
        exclude_reservation_id: int = None,
    ) -> Dict:
        """
        Check if pieces are available for the given date range
        Returns dict of conflicts: {piece_id: [conflicting_reservation_ids]}
        """
        conflicts = {}

        # Get overlapping reservations
        overlapping = self.reservation_repo.get_overlapping_reservations(
            start_date, end_date, exclude_reservation_id
        )

        # Check each piece
        for piece_id in piece_ids:
            piece = self.piece_repo.get_by_id(piece_id)
            if not piece:
                conflicts[piece_id] = ["Piece not found"]
                continue

            # Check if piece is lost or damaged
            from config.enums import Condition
            if piece.is_lost:
                conflicts[piece_id] = ["Piece is lost"]
                continue
            if piece.condition == Condition.DAMAGED:
                conflicts[piece_id] = ["Piece is damaged"]
                continue

            # Check for reservation conflicts
            # overlap check done via overlapping list which is already filtered by start/end date
            piece_conflicts = []
            for reservation in overlapping:
                # IMPORTANT: Only overlapping reservations with certain statuses
                from config.enums import ReservationStatus
                if reservation.status == ReservationStatus.CANCELLED:
                    continue
                
                reserved_piece_ids = [
                    rp.piece_id for rp in reservation.reservation_items
                ]
                if piece_id in reserved_piece_ids:
                    piece_conflicts.append(reservation.id)

            if piece_conflicts:
                conflicts[piece_id] = piece_conflicts

        return conflicts

    def is_piece_available(
        self, piece_id: int, start_date: datetime, end_date: datetime
    ) -> bool:
        """Simple check if a single piece is available"""
        conflicts = self.check_pieces_availability([piece_id], start_date, end_date)
        return len(conflicts) == 0

    def get_available_pieces_for_series(
        self, series_id: int, start_date: datetime, end_date: datetime
    ) -> List[int]:
        """Get all available pieces for a series in a date range"""
        pieces = self.piece_repo.get_by_series(series_id)
        available = []

        for piece in pieces:
            if self.is_piece_available(piece.id, start_date, end_date):
                available.append(piece.id)

        return available
