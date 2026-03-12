from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
    Enum,
    func,
)
from sqlalchemy.orm import relationship, validates
import re
from datetime import date

from config.enums import PieceType, Condition, SeriesCategory, ClothingSize
from .base import Base


class Piece(Base):
    __tablename__ = "pieces"

    id = Column(Integer, primary_key=True, autoincrement=True)
    display_id = Column(String(50), unique=True, nullable=False)
    
    series_id = Column(Integer, ForeignKey("series.id"), nullable=False, index=True)
    category = Column(Enum(SeriesCategory), nullable=False)
    piece_type = Column(Enum(PieceType), nullable=True)  # only for COSTUME
    size_numeric = Column(Integer, nullable=True)
    size_text = Column(Enum(ClothingSize), nullable=True)  # only for CHEMISE
    unit_number = Column(Integer, nullable=True)  # only for ACCESSOIRE
    current_length = Column(Integer, nullable=True)  # only for COSTUME PANTS
    
    condition = Column(Enum(Condition), nullable=False, default=Condition.NEW)
    is_lost = Column(Boolean, default=False, nullable=False)
    notes = Column(String(500), nullable=True)
    
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Constraints per category
    __table_args__ = (
        UniqueConstraint("display_id", name="uq_piece_display_id"),
        CheckConstraint(
            "(category != 'COSTUME') OR (piece_type IS NOT NULL AND size_numeric BETWEEN 44 AND 66)",
            name="ck_costume_fields",
        ),
        CheckConstraint(
            "(category != 'CHEMISE') OR (size_text IS NOT NULL)",
            name="ck_chemise_fields",
        ),
        CheckConstraint(
            "(category != 'SHOES') OR (size_numeric BETWEEN 38 AND 46)",
            name="ck_shoes_fields",
        ),
        CheckConstraint(
            "(category != 'ACCESSOIRE') OR (unit_number IS NOT NULL AND unit_number > 0)",
            name="ck_accessoire_fields",
        ),
    )

    # Relations
    series = relationship("Series", back_populates="pieces")

    reservation_items = relationship(
        "ReservationItem",
        back_populates="piece",
        cascade="all, delete-orphan",
        lazy="select",
    )

    cleaning_queue = relationship(
        "CleaningQueue",
        back_populates="piece",
        cascade="all, delete-orphan",
        order_by="desc(CleaningQueue.start_time)",
        lazy="select",
    )

    @validates("display_id")
    def validate_display_id(self, key, value):
        if not value:
            raise ValueError("display_id cannot be empty")
        return value

    @property
    def display_size(self) -> str:
        if self.category == SeriesCategory.CHEMISE and self.size_text:
            return self.size_text.value
        elif self.category == SeriesCategory.COSTUME and self.size_numeric:
            return str(self.size_numeric)
        elif self.category == SeriesCategory.SHOES and self.size_numeric:
            return str(self.size_numeric)
        elif self.category == SeriesCategory.ACCESSOIRE and self.unit_number:
            return f"Unit {self.unit_number}"
        return "N/A"

    @property
    def is_in_cleaning(self) -> bool:
        """True if an active cleaning queue entry exists."""
        return any(not cq.completed for cq in self.cleaning_queue)

    @property
    def is_available(self) -> bool:
        """Available if not lost, condition not damaged, not in cleaning, and no active reservation today."""
        if self.is_lost or self.condition == Condition.DAMAGED or self.is_in_cleaning:
            return False
            
        today = date.today()
        # Find if there are active reservations overlapping today
        for item in self.reservation_items:
            # item.reservation must be checked
            res = item.reservation
            # Assuming Reservation has pickup_date and return_date and status
            if res and res.status not in ["RETURNED", "CANCELLED", "COMPLETED"]:
                # simplified check, real check requires model loaded
                if res.pickup_date and res.expected_return_date:
                    if res.pickup_date <= today <= res.expected_return_date:
                        return False
        return True

    @property
    def next_available_date(self):
        """Earliest date this piece becomes free."""
        if self.is_in_cleaning:
            active_cleaning = [cq for cq in self.cleaning_queue if not cq.completed]
            if active_cleaning:
                return max(cq.expected_ready_time for cq in active_cleaning)
                
        # Check reservations
        latest_return = None
        for item in self.reservation_items:
            res = item.reservation
            if res and res.status not in ["RETURNED", "CANCELLED", "COMPLETED"]:
                if latest_return is None or res.expected_return_date > latest_return:
                    latest_return = res.expected_return_date
        return latest_return

    def can_be_reserved(self) -> bool:
        return self.is_available

    def __repr__(self) -> str:
        lost = " [LOST]" if self.is_lost else ""
        return (
            f"<Piece(id={self.id}, display='{self.display_id}', "
            f"category='{self.category.value if self.category else None}', "
            f"condition='{self.condition.value if self.condition else None}'{lost})>"
        )
