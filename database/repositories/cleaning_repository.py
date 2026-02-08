"""
Cleaning Repository - Data Access Layer
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from database.models import CleaningRecord


class CleaningRepository:
    """Handle all database operations for cleaning records"""

    def __init__(self, session: Session):
        self.session = session

    def create(self, record: CleaningRecord) -> CleaningRecord:
        """Create a new cleaning record"""
        self.session.add(record)
        self.session.flush()
        return record

    def get_by_id(self, record_id: int) -> Optional[CleaningRecord]:
        """Get cleaning record by ID"""
        return (
            self.session.query(CleaningRecord)
            .filter(CleaningRecord.id == record_id)
            .first()
        )

    def get_all(self) -> List[CleaningRecord]:
        """Get all cleaning records"""
        return self.session.query(CleaningRecord).all()

    def get_by_piece(self, piece_id: int) -> List[CleaningRecord]:
        """Get all cleaning records for a piece"""
        return (
            self.session.query(CleaningRecord)
            .filter(CleaningRecord.piece_id == piece_id)
            .all()
        )

    def get_queue(self) -> List[CleaningRecord]:
        """Get pending cleaning records (in queue)"""
        return (
            self.session.query(CleaningRecord)
            .filter(CleaningRecord.completed_date.is_(None))
            .order_by(CleaningRecord.queued_date)
            .all()
        )

    def get_in_progress(self) -> List[CleaningRecord]:
        """Get cleaning records currently in progress"""
        return (
            self.session.query(CleaningRecord)
            .filter(
                CleaningRecord.started_date.isnot(None),
                CleaningRecord.completed_date.is_(None),
            )
            .all()
        )

    def update(self, record: CleaningRecord) -> CleaningRecord:
        """Update cleaning record"""
        self.session.flush()
        return record

    def delete(self, record_id: int) -> bool:
        """Delete cleaning record"""
        record = self.get_by_id(record_id)
        if record:
            self.session.delete(record)
            self.session.flush()
            return True
        return False
