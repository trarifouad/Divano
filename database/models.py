"""
SQLAlchemy Models - All Table Definitions
"""

from datetime import datetime
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    ForeignKey,
    Text,
    Boolean,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class Client(Base):
    """Client/Customer table"""

    __tablename__ = "clients"

    id = Column(Integer, primary_key=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    phone = Column(String(20), nullable=False, unique=True)
    email = Column(String(150))
    address = Column(Text)
    notes = Column(Text)
    isActive = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    reservations = relationship(
        "Reservation", back_populates="client", cascade="all, delete-orphan"
    )


class Series(Base):
    """Costume Series (e.g., "Karakou Algerien")"""

    __tablename__ = "series"

    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    costume_type = Column(String(50))
    age_category = Column(String(20))
    base_price = Column(Float, nullable=False)
    photo_path = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    pieces = relationship(
        "Piece", back_populates="series", cascade="all, delete-orphan"
    )


class Piece(Base):
    """Individual costume piece"""

    __tablename__ = "pieces"

    id = Column(Integer, primary_key=True)
    series_id = Column(Integer, ForeignKey("series.id"), nullable=False)
    variant_number = Column(Integer, nullable=False)  # For display ID like s1v46
    size = Column(String(10))
    color = Column(String(50))
    pants_length_cm = Column(Integer)  # For intelligent matching
    condition_notes = Column(Text)
    purchase_date = Column(DateTime)
    purchase_price = Column(Float)
    status = Column(String(20), default="available")  # Calculated dynamically
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    series = relationship("Series", back_populates="pieces")
    reservation_pieces = relationship(
        "ReservationPiece", back_populates="piece", cascade="all, delete-orphan"
    )
    cleaning_records = relationship(
        "CleaningRecord", back_populates="piece", cascade="all, delete-orphan"
    )


class Reservation(Base):
    """Reservation/Rental"""

    __tablename__ = "reservations"

    id = Column(Integer, primary_key=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    reservation_date = Column(DateTime, default=datetime.utcnow)
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    actual_return_date = Column(DateTime)
    total_price = Column(Float, nullable=False)
    deposit_amount = Column(Float, default=0)
    status = Column(String(20), default="pending")
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    client = relationship("Client", back_populates="reservations")
    reservation_pieces = relationship(
        "ReservationPiece", back_populates="reservation", cascade="all, delete-orphan"
    )
    payments = relationship(
        "Payment", back_populates="reservation", cascade="all, delete-orphan"
    )


class ReservationPiece(Base):
    """Junction table for Reservation-Piece many-to-many"""

    __tablename__ = "reservation_pieces"

    id = Column(Integer, primary_key=True)
    reservation_id = Column(Integer, ForeignKey("reservations.id"), nullable=False)
    piece_id = Column(Integer, ForeignKey("pieces.id"), nullable=False)
    rental_price = Column(Float, nullable=False)

    # Relationships
    reservation = relationship("Reservation", back_populates="reservation_pieces")
    piece = relationship("Piece", back_populates="reservation_pieces")


class Payment(Base):
    """Payment records"""

    __tablename__ = "payments"

    id = Column(Integer, primary_key=True)
    reservation_id = Column(Integer, ForeignKey("reservations.id"), nullable=False)
    amount = Column(Float, nullable=False)
    payment_method = Column(String(20), nullable=False)
    payment_date = Column(DateTime, default=datetime.utcnow)
    is_refund = Column(Boolean, default=False)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    reservation = relationship("Reservation", back_populates="payments")


class CleaningRecord(Base):
    """Cleaning queue and history"""

    __tablename__ = "cleaning_records"

    id = Column(Integer, primary_key=True)
    piece_id = Column(Integer, ForeignKey("pieces.id"), nullable=False)
    cleaning_type = Column(String(20), default="standard")
    queued_date = Column(DateTime, default=datetime.utcnow)
    started_date = Column(DateTime)
    completed_date = Column(DateTime)
    cost = Column(Float)
    notes = Column(Text)

    # Relationships
    piece = relationship("Piece", back_populates="cleaning_records")


class Settings(Base):
    """Application settings stored in database"""

    __tablename__ = "settings"

    id = Column(Integer, primary_key=True)
    key = Column(String(100), unique=True, nullable=False)
    value = Column(Text)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Notification(Base):
    """Payment records"""

    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
