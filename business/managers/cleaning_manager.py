"""
Cleaning Manager - Orchestrate cleaning workflows
"""

from datetime import datetime
from sqlalchemy.orm import Session
from database.repositories.cleaning_repository import CleaningRepository
from database.repositories.piece_repository import PieceRepository
from database.models import CleaningRecord


class CleaningManager:
    """Manage cleaning operations"""

    def __init__(self, session: Session):
        self.session = session
        self.cleaning_repo = CleaningRepository(session)
        self.piece_repo = PieceRepository(session)

    def add_to_queue(
        self, piece_id: int, cleaning_type: str = "standard", notes: str = None
    ) -> CleaningRecord:
        """Add a piece to the cleaning queue"""
        piece = self.piece_repo.get_by_id(piece_id)
        if not piece:
            raise ValueError(f"Piece {piece_id} not found")

        # Update piece status
        piece.status = "cleaning"
        self.piece_repo.update(piece)

        # Create cleaning record
        record = CleaningRecord(
            piece_id=piece_id, cleaning_type=cleaning_type, notes=notes
        )

        return self.cleaning_repo.create(record)

    def start_cleaning(self, record_id: int) -> CleaningRecord:
        """Mark cleaning as started"""
        record = self.cleaning_repo.get_by_id(record_id)
        if not record:
            raise ValueError(f"Cleaning record {record_id} not found")

        record.started_date = datetime.utcnow()
        return self.cleaning_repo.update(record)

    def complete_cleaning(self, record_id: int, cost: float = None) -> CleaningRecord:
        """Mark cleaning as completed"""
        record = self.cleaning_repo.get_by_id(record_id)
        if not record:
            raise ValueError(f"Cleaning record {record_id} not found")

        record.completed_date = datetime.utcnow()
        if cost is not None:
            record.cost = cost

        # Update piece status back to available
        piece = self.piece_repo.get_by_id(record.piece_id)
        piece.status = "available"
        self.piece_repo.update(piece)

        return self.cleaning_repo.update(record)

    def get_queue_summary(self) -> dict:
        """Get cleaning queue statistics"""
        queue = self.cleaning_repo.get_queue()
        in_progress = self.cleaning_repo.get_in_progress()

        return {
            "total_in_queue": len(queue),
            "in_progress": len(in_progress),
            "pending": len([r for r in queue if not r.started_date]),
            "queue": queue,
        }
