import re

from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    func,
)
from sqlalchemy.orm import relationship, validates

from .base import Base


# ──────────────────────────────────────────────
#  CLIENT
# ──────────────────────────────────────────────
class Client(Base):
    """Client / Customer

    Contraintes :
        - phone : format +213[567][0-9]{8}, UNIQUE
        - Soft delete si réservations existent
        - Hard delete uniquement si aucune réservation
    """

    __tablename__ = "clients"

    # Format attendu : +213 suivi de 5, 6 ou 7 puis 8 chiffres
    PHONE_REGEX = re.compile(r"^\+213[567]\d{8}$")

    id        = Column(Integer, primary_key=True, autoincrement=True)
    phone     = Column(String(20), nullable=False, unique=True)
    full_name = Column(String(200), nullable=False)
    email     = Column(String(200), nullable=True)
    notes     = Column(String(1000), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # NOTE: No CheckConstraint — SQLite does not support the PostgreSQL `~`
    # regex operator. Phone format is enforced by @validates below (Python
    # layer) and by the Pydantic schema in the FastAPI router (API layer).

    # ── Validators ──
    @validates("phone")
    def validate_phone(self, key, value):
        """Valide le format : +213[567]XXXXXXXX (12 caractères)."""
        if not self.PHONE_REGEX.match(value):
            raise ValueError(
                f"Format de téléphone invalide : '{value}'. "
                f"Attendu : +213 suivi de 5/6/7 puis 8 chiffres (ex: +213551234567)"
            )
        return value

    # ── Relations ──
    reservations = relationship(
        "Reservation",
        back_populates="client",
        cascade="all, delete-orphan",
        order_by="desc(Reservation.created_at)",
        lazy="dynamic",
    )

    # ── Derived / Computed ──
    @property
    def phone_display(self) -> str:
        """Format d'affichage : +213 X XX XX XX XX"""
        p = self.phone.replace("+213", "")
        if len(p) == 9:
            return f"+213 {p[0]} {p[1:3]} {p[3:5]} {p[5:7]} {p[7:9]}"
        return self.phone

    @property
    def total_reservations(self) -> int:
        return self.reservations.count()

    @property
    def outstanding_balance(self) -> float:
        """Somme des soldes restants sur toutes les réservations."""
        return sum(
            r.remaining_balance for r in self.reservations if r.remaining_balance > 0
        )

    # ── Business Logic ──
    def can_delete(self) -> bool:
        """Hard delete uniquement si aucune réservation."""
        return self.total_reservations == 0

    def soft_delete(self) -> None:
        self.is_active = False

    def __repr__(self) -> str:
        return (
            f"<Client(id={self.id}, name='{self.full_name}', "
            f"phone='{self.phone}', active={self.is_active})>"
        )