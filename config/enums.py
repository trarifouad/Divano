from enum import Enum


class UserRole(Enum):
    OWNER = "owner"
    EMPLOYEE = "employee"


class BackupType(Enum):
    """Type de sauvegarde"""

    MANUAL = "manual"
    AUTO = "auto"


class BackupStatus(Enum):
    """Statut de sauvegarde"""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class PieceType(Enum):
    """Type de pièce de costume"""

    GILET = "g"  # Gilet
    PANTALON = "p"  # Pantalon
    VESTE = "v"  # Veste


class Condition(Enum):
    """État physique d'une pièce

    Note: LOST n'est plus ici — on utilise le champ `is_lost` sur Piece.
    LOST est un état (où est la pièce?) pas une condition (quel état physique?).
    """

    NEW = "new"
    GOOD = "good"
    FAIR = "fair"
    DAMAGED = "damaged"


class CostumeType(Enum):
    """Type de costume (nombre de pièces)"""

    TWO_PIECE = "2p"  # Veste + Pantalon
    THREE_PIECE = "3p"  # Gilet + Pantalon + Veste


# ──────────────────────────────────────────────
#  RESERVATION
# ──────────────────────────────────────────────


class ReservationStatus(Enum):
    """Cycle de vie d'une réservation :
    PENDING → CONFIRMED → PICKED_UP → RETURNED → CLEANING → COMPLETED
        ↓      ↓
    CANCELLED  (depuis PENDING ou CONFIRMED)
    """

    PENDING = "pending"
    CONFIRMED = "confirmed"
    PICKED_UP = "picked_up"
    RETURNED = "returned"
    CLEANING = "cleaning"
    CANCELLED = "cancelled"


# ──────────────────────────────────────────────
#  PAYMENT
# ──────────────────────────────────────────────


class PaymentStatus(Enum):
    """Statut de paiement calculé dynamiquement"""

    UNPAID = "unpaid"
    PARTIALLY_PAID = "partially_paid"
    FULLY_PAID = "fully_paid"
    OVERPAID = "overpaid"


class PaymentType(Enum):
    """Type de transaction financière"""

    ADVANCE = "advance"  # Avance / Acompte
    REMAINING = "remaining"  # Solde restant
    FULL = "full"  # Paiement intégral
    REFUND = "refund"  # Remboursement


class PaymentMethod(Enum):
    """Méthode de paiement (labels uniquement, pas de traitement en ligne)

    Exemples :
    - CASH : Espèces
    - MOBILE_TRANSFER : BaridiMob, Dahabia
    """

    CASH = "cash"
    MOBILE_TRANSFER = "mobile_transfer"


# ──────────────────────────────────────────────
#  NOTIFICATION SYSTEM
# ──────────────────────────────────────────────


class ActionType(Enum):
    """Statut de lecture d'une notification"""

    READ = "read"
    UNREAD = "unread"
    DISMISSED = "dismissed"
    ACTIONED = "actioned"
    SNOOZED = "snoozed"


class NotificationPriority(Enum):
    """Priorité d'une notification"""

    HIGHEST = 1
    HIGH = 2
    MEDIUM = 3
    LOW = 4
    LOWEST = 5


class NotificationCategory(Enum):
    """Catégorie de notification — détermine le niveau de priorité

    CRITICAL : Toujours affiché, ne peut pas être désactivé, bypass quiet hours
    IMPORTANT : Peut être snooze, haute priorité
    INFO : Peut être désactivé, basse priorité
    """

    CRITICAL = "critical"
    IMPORTANT = "important"
    INFO = "info"


class NotificationType(Enum):

    # Critical
    LATE_RETURN = "late_return"
    PAYMENT_OVERDUE = "payment_overdue"
    DOUBLE_BOOKING_PREVENTED = "double_booking_prevented"
    PIECE_DAMAGED = "piece_damaged"

    # Important
    PICKUPS_TODAY = "pickups_today"
    RETURNS_DUE_TODAY = "returns_due_today"
    CLEANING_COMPLETED = "cleaning_completed"
    LOW_INVENTORY = "low_inventory"

    # Info
    NEW_RESERVATION = "new_reservation"
    PAYMENT_RECEIVED = "payment_received"
    RESERVATION_CANCELLED = "reservation_cancelled"
    BACKUP_COMPLETED = "backup_completed"
    BACKUP_FAILED = "backup_failed"


# ──────────────────────────────────────────────
# LANGUAGE
# ──────────────────────────────────────────────


class TemplateLanguage(Enum):
    """Langue du template"""

    FRENCH = "fr"
    ARABIC = "ar"
    ENGLISH = "en"
