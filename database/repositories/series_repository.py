"""
Series Repository - Data Access Layer
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from database.models import Series


class SeriesRepository:
    """Handle all database operations for costume series"""

    def __init__(self, session: Session):
        self.session = session

    def create(self, series: Series) -> Series:
        """Create a new series"""
        self.session.add(series)
        self.session.flush()
        return series

    def get_by_id(self, series_id: int) -> Optional[Series]:
        """Get series by ID"""
        return self.session.query(Series).filter(Series.id == series_id).first()

    def get_all(self) -> List[Series]:
        """Get all series"""
        return self.session.query(Series).all()

    def search(self, query: str) -> List[Series]:
        """Search series by name or description"""
        search_pattern = f"%{query}%"
        return (
            self.session.query(Series)
            .filter(
                (Series.name.like(search_pattern))
                | (Series.description.like(search_pattern))
            )
            .all()
        )

    def get_by_type(self, costume_type: str) -> List[Series]:
        """Get series by costume type"""
        return (
            self.session.query(Series).filter(Series.costume_type == costume_type).all()
        )

    def update(self, series: Series) -> Series:
        """Update series"""
        self.session.flush()
        return series

    def delete(self, series_id: int) -> bool:
        """Delete series"""
        series = self.get_by_id(series_id)
        if series:
            self.session.delete(series)
            self.session.flush()
            return True
        return False
