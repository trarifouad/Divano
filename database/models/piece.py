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

from config.enums import PieceType, Condition
from .base import Base


# ──────────────────────────────────────────────
#  PIECE  (pièce individuelle de costume)
# ──────────────────────────────────────────────
class Piece(Base):
    """Pièce individuelle rattachée à une série

    display_id : identifiant lisible, format s{series_id}{type}{size}
        Exemples : s1v46, s15p52, s234j64
        Type letters : v=Vest, p=Pants, g=Gilet

    current_length : uniquement pour les pantalons (88-120 cm)
        NULL pour les gilets et vestes

    is_lost : drapeau séparé de la condition physique
        Un pantalon « GOOD » peut être perdu → is_lost=True, condition=good
    """

    __tablename__ = "pieces"

    id = Column(Integer, primary_key=True, autoincrement=True)
    series_id = Column(Integer, ForeignKey("series.id"), nullable=False, index=True)
    display_id = Column(String(20), unique=True, nullable=False)
    piece_type = Column(Enum(PieceType), nullable=False)  # PieceType enum: v, p, g
    size = Column(Integer, nullable=False)  # 44-66
    condition = Column(
        Enum(Condition), nullable=False, default=Condition.NEW
    )  # Condition enum
    current_length = Column(Integer, nullable=True)  # Pantalons uniquement (88-120 cm)
    is_lost = Column(Boolean, default=False, nullable=False)
    notes = Column(String(500), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # ── Contraintes ──
    __table_args__ = (
        UniqueConstraint("display_id", name="uq_piece_display_id"),
        CheckConstraint("size >= 44 AND size <= 66", name="ck_piece_size_range"),
        CheckConstraint(
            "current_length IS NULL OR (current_length >= 88 AND current_length <= 120)",
            name="ck_piece_length_range",
        ),
    )

    # ── Relations ──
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

    # ── Validations ──
    @validates("display_id")
    def validate_display_id(self, key, value):
        if not value:
            raise ValueError("display_id ne peut pas être vide")
        if not re.match(r"^s\d+[vpg]\d+$", value):
            raise ValueError(
                f"Format display_id invalide : {value}. "
                "Format attendu : s{series_id}{v|p|g}{size} (ex: s1v46, s15p52)"
            )
        return value

    # ── Derived / Computed ──
    @property
    def is_available(self) -> bool:
        """Disponible si condition OK, pas perdu, et pas en nettoyage."""
        if self.condition == "damaged":
            return False
        if self.is_lost:
            return False
        if self.is_in_cleaning:
            return False
        return True

    @property
    def is_in_cleaning(self) -> bool:
        """True si une entrée de nettoyage active (completed=False) existe."""
        return any(not cq.completed for cq in self.cleaning_queue)

    @property
    def next_available_date(self):
        """Date prochaine de disponibilité (après nettoyage)."""
        active_cleaning = [cq for cq in self.cleaning_queue if not cq.completed]
        if active_cleaning:
            return max(cq.expected_ready_time for cq in active_cleaning)
        return None

    @staticmethod
    def generate_display_id(series_id: int, piece_type: str, size: int) -> str:
        """Génère le display_id : s{series_id}{type}{size}"""
        return f"s{series_id}{piece_type}{size}"

    def can_be_reserved(self) -> bool:
        """True si la pièce peut être réservée."""
        return self.is_available

    def mark_as_lost(self, reason: str = None) -> None:
        """Marquer la pièce comme perdue."""
        self.is_lost = True
        if reason and self.notes:
            self.notes = f"{self.notes}\n[LOST] {reason}"
        elif reason:
            self.notes = f"[LOST] {reason}"

    def __repr__(self) -> str:
        lost = " [LOST]" if self.is_lost else ""
        return (
            f"<Piece(id={self.id}, display='{self.display_id}', "
            f"type='{self.piece_type}', size={self.size}, "
            f"condition='{self.condition}'{lost})>"
        )
