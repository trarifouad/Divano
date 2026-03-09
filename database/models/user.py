import bcrypt
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    Enum,
    func,
)
from sqlalchemy.orm import relationship
from config.enums import UserRole

from .base import Base


# ──────────────────────────────────────────────
#  USER
# ──────────────────────────────────────────────
class User(Base):
    """Utilisateur du système (employé / propriétaire)

    Rôles :
        - owner : accès complet
        - employee : accès restreint
    """

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    full_name = Column(String(200), nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.EMPLOYEE)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    # ── Relations ──
    reservations = relationship(
        "Reservation",
        back_populates="created_by_user",
        lazy="dynamic",
    )

    payments = relationship(
        "Payment",
        back_populates="recorded_by_user",
        lazy="dynamic",
    )

    # ── Methods ──
    def set_password(self, password: str) -> None:
        """Hash and store the password using bcrypt."""
        salt = bcrypt.gensalt()
        self.password_hash = bcrypt.hashpw(password.encode("utf-8"), salt).decode(
            "utf-8"
        )

    def check_password(self, password: str) -> bool:
        """Verify a plain-text password against the stored hash."""
        return bcrypt.checkpw(
            password.encode("utf-8"),
            self.password_hash.encode("utf-8"),
        )

    def is_owner(self) -> bool:
        return self.role == UserRole.OWNER

    def __repr__(self) -> str:
        return f"<User(id={self.id}, username='{self.username}', role='{self.role.value}')>"
