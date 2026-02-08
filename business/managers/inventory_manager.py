"""
Inventory Manager - Orchestrate inventory-related workflows
"""

from sqlalchemy.orm import Session
from database.repositories.series_repository import SeriesRepository
from database.repositories.piece_repository import PieceRepository
from database.models import Series, Piece
from business.services.piece_status_calculator import PieceStatusCalculator


class InventoryManager:
    """Manage inventory operations"""

    def __init__(self, session: Session):
        self.session = session
        self.series_repo = SeriesRepository(session)
        self.piece_repo = PieceRepository(session)
        self.status_calculator = PieceStatusCalculator(session)

    def create_series(self, name: str, base_price: float, **kwargs) -> Series:
        """Create a new costume series"""
        series = Series(name=name, base_price=base_price, **kwargs)
        return self.series_repo.create(series)

    def create_piece(self, series_id: int, variant_number: int, **kwargs) -> Piece:
        """Create a new piece in a series"""
        series = self.series_repo.get_by_id(series_id)
        if not series:
            raise ValueError(f"Series {series_id} not found")

        piece = Piece(series_id=series_id, variant_number=variant_number, **kwargs)
        return self.piece_repo.create(piece)

    def get_piece_display_id(self, piece: Piece) -> str:
        """Generate display ID like s1v46"""
        return f"s{piece.series_id}v{piece.variant_number}"

    def update_piece_statuses(self):
        """Update all piece statuses based on current reservations"""
        pieces = self.piece_repo.get_all()
        for piece in pieces:
            new_status = self.status_calculator.calculate_status(piece.id)
            if piece.status != new_status:
                piece.status = new_status
                self.piece_repo.update(piece)

    def get_inventory_summary(self) -> dict:
        """Get inventory statistics"""
        all_pieces = self.piece_repo.get_all()
        return {
            "total_pieces": len(all_pieces),
            "available": len([p for p in all_pieces if p.status == "available"]),
            "rented": len([p for p in all_pieces if p.status == "rented"]),
            "reserved": len([p for p in all_pieces if p.status == "reserved"]),
            "cleaning": len([p for p in all_pieces if p.status == "cleaning"]),
            "maintenance": len([p for p in all_pieces if p.status == "maintenance"]),
        }
