"""
Piece Status Calculator Service - Dynamic status calculation
⭐⭐⭐ CRITICAL SERVICE ⭐⭐⭐
This service calculates the real-time status of pieces based on reservations
"""

from datetime import datetime
from sqlalchemy.orm import Session
from database.repositories.piece_repository import PieceRepository
from database.repositories.cleaning_repository import CleaningRepository
from config.constants import *


class PieceStatusCalculator:
    """Calculate dynamic piece status based on current state"""

    def __init__(self, session: Session):
        self.session = session
        self.piece_repo = PieceRepository(session)
        self.cleaning_repo = CleaningRepository(session)

    def calculate_status(self, piece_id: int) -> str:
        """
        Calculate the current status of a piece
        Priority order:
        1. Retired (permanent)
        2. Maintenance (manual)
        3. Cleaning (has active cleaning record)
        4. Rented (currently in active rental)
        5. Reserved (has upcoming reservation)
        6. Available (default)
        """
        piece = self.piece_repo.get_by_id(piece_id)
        if not piece:
            return STATUS_AVAILABLE

        # Check permanent/manual statuses first
        if piece.status == STATUS_RETIRED:
            return STATUS_RETIRED

        if piece.status == STATUS_MAINTENANCE:
            return STATUS_MAINTENANCE

        # Check if in cleaning
        cleaning_records = self.cleaning_repo.get_by_piece(piece_id)
        active_cleaning = [r for r in cleaning_records if not r.completed_date]
        if active_cleaning:
            return STATUS_CLEANING

        # Check reservations
        now = datetime.utcnow()

        for res_piece in piece.reservation_pieces:
            reservation = res_piece.reservation

            # Skip cancelled reservations
            if reservation.status == RESERVATION_CANCELLED:
                continue

            # Check if currently rented (active reservation)
            if reservation.status == RESERVATION_ACTIVE:
                if reservation.start_date <= now <= reservation.end_date:
                    return STATUS_RENTED

            # Check if reserved for future
            if reservation.status in [RESERVATION_PENDING, RESERVATION_CONFIRMED]:
                if reservation.start_date > now:
                    return STATUS_RESERVED

        # Default to available
        return STATUS_AVAILABLE

    def update_all_piece_statuses(self):
        """Update status for all pieces in the database"""
        pieces = self.piece_repo.get_all()
        updated_count = 0

        for piece in pieces:
            # Skip if manually set to maintenance or retired
            if piece.status in [STATUS_MAINTENANCE, STATUS_RETIRED]:
                continue

            new_status = self.calculate_status(piece.id)
            if piece.status != new_status:
                piece.status = new_status
                self.piece_repo.update(piece)
                updated_count += 1

        return updated_count
