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

from config.enums import CostumeType
from .base import Base


# ──────────────────────────────────────────────
#  SERIES  (gamme de costumes)
# ──────────────────────────────────────────────
class Series(Base):
    """Série / gamme de costume (ex. « Karakou Bleu »)

    costume_type :
    - '2-piece' → Veste + Pantalon par taille
    - '3-piece' → Gilet + Veste + Pantalon par taille

    Financial tracking :
    - purchase_date : Date d'acquisition
    - purchase_cost : Coût total d'investissement
    - default_rental_price : Prix de location suggéré
    """

    __tablename__ = "series"

    id = Column(Integer, primary_key=True, autoincrement=True)
    series_name = Column(String(200), nullable=False)
    color = Column(String(50), nullable=False)
    costume_type = Column(Enum(CostumeType), nullable=False)  # CostumeType enum
    photo_path = Column(String(500), nullable=True)  # Legacy single photo

    # ── Financial Attributes ──
    purchase_date = Column(Date, nullable=True)
    purchase_cost = Column(Float, nullable=True)  # decimal(10,2)
    default_rental_price = Column(Float, nullable=True)  # decimal(10,2)

    # ── Metadata ──
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # ── Relations ──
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

    # ── Helpers ──
    @property
    def piece_count(self) -> int:
        return self.pieces.count()

    def get_available_sizes(self) -> list:
        """Liste des tailles avec au moins une pièce disponible."""
        return list(set(p.size for p in self.pieces if p.is_available))

    def calculate_total_investment(self) -> float:
        """Coût total d'achat de la série."""
        return float(self.purchase_cost) if self.purchase_cost else 0.0

    def __repr__(self) -> str:
        return (
            f"<Series(id={self.id}, name='{self.series_name}', "
            f"color='{self.color}', type='{self.costume_type}')>"
        )
