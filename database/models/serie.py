from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    Date,
    Enum,
    func,
)
from sqlalchemy.orm import relationship

from config.enums import CostumeType, SeriesCategory
from .base import Base


class Series(Base):
    """
    Series model for rental items (Costumes, Chemises, Shoes, Accessoires).
    """

    __tablename__ = "series"

    id = Column(Integer, primary_key=True, autoincrement=True)
    series_name = Column(String(200), nullable=False)
    color = Column(String(50), nullable=True)
    category = Column(Enum(SeriesCategory), nullable=False)
    costume_type = Column(Enum(CostumeType), nullable=True)  # only if category=COSTUME
    photo_path = Column(String(500), nullable=True)

    # Financial Attributes
    purchase_date = Column(Date, nullable=True)
    purchase_cost = Column(Float, nullable=True) 
    default_rental_price = Column(Float, nullable=True)

    # Metadata
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relations
    pieces = relationship(
        "Piece",
        back_populates="series",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )

    photos = relationship(
        "SeriesPhoto",
        back_populates="series",
        cascade="all, delete-orphan",
        order_by="SeriesPhoto.display_order",
        lazy="select",
    )

    @property
    def piece_count(self) -> int:
        return self.pieces.count()

    def __repr__(self) -> str:
        return (
            f"<Series(id={self.id}, name='{self.series_name}', "
            f"category='{self.category.value if self.category else None}', "
            f"type='{self.costume_type.value if self.costume_type else None}')>"
        )
