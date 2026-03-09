"""
Database Model Package

Tous les modèles SQLAlchemy sont définis dans des fichiers séparés.
Ce __init__.py les ré-exporte pour un import centralisé.
"""

from .base import Base

from .client import Client
from .serie import Series
from .serie_photo import SeriesPhoto
from .piece import Piece
from .reservation import Reservation
from .reservation_item import ReservationItem
from .payment import Payment
from .cleaning_queue import CleaningQueue
from .settings import Settings
from .user import User
from .notification import Notification
from .notification_preference import NotificationPreference
from .notification_history import NotificationHistory

__all__ = [
    "Base",
    "Client",
    "Series",
    "SeriesPhoto",
    "Piece",
    "Reservation",
    "ReservationItem",
    "Payment",
    "CleaningQueue",
    "Settings",
    "User",
    "Notification",
    "NotificationPreference",
    "NotificationHistory",
]
