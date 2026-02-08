"""
Piece Repository - Data Access Layer
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from database.models import Piece


class PieceRepository:
    """Handle all database operations for costume pieces"""

    def __init__(self, session: Session):
        self.session = session

    def create(self, piece: Piece) -> Piece:
        """Create a new piece"""
        self.session.add(piece)
        self.session.flush()
        return piece

    def get_by_id(self, piece_id: int) -> Optional[Piece]:
        """Get piece by ID"""
        return self.session.query(Piece).filter(Piece.id == piece_id).first()

    def get_all(self) -> List[Piece]:
        """Get all pieces"""
        return self.session.query(Piece).all()

    def get_by_series(self, series_id: int) -> List[Piece]:
        """Get all pieces in a series"""
        return self.session.query(Piece).filter(Piece.series_id == series_id).all()

    def get_by_status(self, status: str) -> List[Piece]:
        """Get pieces by status"""
        return self.session.query(Piece).filter(Piece.status == status).all()

    def get_available_pieces(self, series_id: int = None) -> List[Piece]:
        """Get available pieces, optionally filtered by series"""
        query = self.session.query(Piece).filter(Piece.status == "available")
        if series_id:
            query = query.filter(Piece.series_id == series_id)
        return query.all()

    def update(self, piece: Piece) -> Piece:
        """Update piece"""
        self.session.flush()
        return piece

    def delete(self, piece_id: int) -> bool:
        """Delete piece"""
        piece = self.get_by_id(piece_id)
        if piece:
            self.session.delete(piece)
            self.session.flush()
            return True
        return False
