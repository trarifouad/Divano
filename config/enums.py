"""
Enumerations — Toutes les valeurs métier du système
====================================================
Basé sur le diagramme de classes Class.puml v3.2
"""

from enum import Enum


# ──────────────────────────────────────────────
#  INVENTORY
# ──────────────────────────────────────────────


class PieceType(str, Enum):
    """Type de pièce de costume"""

    VEST = "v"  # Gilet
    PANTS = "p"  # Pantalon
    JACKET = "j"  # Veste


class Condition(str, Enum):
    """État physique d'une pièce

    Note: LOST n'est plus ici — on utilise le champ `is_lost` sur Piece.
    LOST est un état (où est la pièce?) pas une condition (quel état physique?).
    """

    NEW = "new"
    GOOD = "good"
    FAIR = "fair"
    DAMAGED = "damaged"


class CostumeType(str, Enum):
    """Type de costume (nombre de pièces)"""

    TWO_PIECE = "2-piece"  # Gilet + Pantalon
    THREE_PIECE = "3-piece"  # Gilet + Pantalon + Veste


# ──────────────────────────────────────────────
#  RESERVATION
# ──────────────────────────────────────────────


class ReservationStatus(str, Enum):
    """Cycle de vie d'une réservation :
    PENDING → CONFIRMED → PICKED_UP → RETURNED → CLEANING → COMPLETED
         ↓
    CANCELLED  (depuis PENDING ou CONFIRMED)
    """

    PENDING = "pending"
    CONFIRMED = "confirmed"
    PICKED_UP = "picked_up"
    RETURNED = "returned"
    CLEANING = "cleaning"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


# ──────────────────────────────────────────────
#  PAYMENT
# ──────────────────────────────────────────────


class PaymentStatus(str, Enum):
    """Statut de paiement calculé dynamiquement"""

    UNPAID = "unpaid"
    PARTIALLY_PAID = "partially_paid"
    FULLY_PAID = "fully_paid"
    OVERPAID = "overpaid"


class PaymentType(str, Enum):
    """Type de transaction financière"""

    ADVANCE = "advance"  # Avance / Acompte
    REMAINING = "remaining"  # Solde restant
    FULL = "full"  # Paiement intégral
    REFUND = "refund"  # Remboursement


class PaymentMethod(str, Enum):
    """Méthode de paiement (labels uniquement, pas de traitement en ligne)

    Exemples algériens :
    - CASH : Espèces
    - MOBILE_TRANSFER : BaridiMob, Dahabia
    - BANK_TRANSFER : CCP, virement bancaire
    - CHECK : Chèque
    - OTHER : Autre méthode
    """

    CASH = "cash"
    MOBILE_TRANSFER = "mobile_transfer"
    BANK_TRANSFER = "bank_transfer"
    CHECK = "check"
    OTHER = "other"


# ──────────────────────────────────────────────
#  AUTHENTICATION / SETTINGS
# ──────────────────────────────────────────────


class AuthMode(str, Enum):
    """Mode d'authentification"""

    PIN = "pin"
    PASSWORD = "password"


# ──────────────────────────────────────────────
#  NOTIFICATION SYSTEM
# ──────────────────────────────────────────────


class NotificationCategory(str, Enum):
    """Catégorie de notification — détermine le niveau de priorité

    CRITICAL : Toujours affiché, ne peut pas être désactivé, bypass quiet hours
    IMPORTANT : Peut être snooze, haute priorité
    INFO : Peut être désactivé, basse priorité
    """

    CRITICAL = "critical"
    IMPORTANT = "important"
    INFO = "info"


class NotificationType(str, Enum):
    """12 types de notifications couvrant tous les événements du système

    CRITICAL:
    - LATE_RETURN, PAYMENT_OVERDUE, DOUBLE_BOOKING_PREVENTED, PIECE_DAMAGED

    IMPORTANT:
    - PICKUPS_TODAY, RETURNS_DUE_TODAY, LOW_INVENTORY

    INFO:
    - CLEANING_COMPLETED, NEW_RESERVATION, PAYMENT_RECEIVED,
      RESERVATION_CANCELLED, BACKUP_COMPLETED
    """

    LATE_RETURN = "late_return"
    PAYMENT_OVERDUE = "payment_overdue"
    DOUBLE_BOOKING_PREVENTED = "double_booking_prevented"
    PIECE_DAMAGED = "piece_damaged"
    PICKUPS_TODAY = "pickups_today"
    RETURNS_DUE_TODAY = "returns_due_today"
    CLEANING_COMPLETED = "cleaning_completed"
    LOW_INVENTORY = "low_inventory"
    NEW_RESERVATION = "new_reservation"
    PAYMENT_RECEIVED = "payment_received"
    RESERVATION_CANCELLED = "reservation_cancelled"
    BACKUP_COMPLETED = "backup_completed"


class ActionType(str, Enum):
    """Type d'action effectuée sur une notification (pour l'historique)"""

    READ = "read"
    DISMISSED = "dismissed"
    ACTIONED = "actioned"
    SNOOZED = "snoozed"
