from .enums import NotificationType, NotificationPriority

TYPE_PRIORITY = {
    NotificationType.LATE_RETURN: NotificationPriority.CRITICAL,
    NotificationType.PAYMENT_OVERDUE: NotificationPriority.CRITICAL,
    NotificationType.DOUBLE_BOOKING_PREVENTED: NotificationPriority.CRITICAL,
    NotificationType.PIECE_DAMAGED: NotificationPriority.CRITICAL,

    NotificationType.PICKUPS_TODAY: NotificationPriority.IMPORTANT,
    NotificationType.RETURNS_DUE_TODAY: NotificationPriority.IMPORTANT,
    NotificationType.LOW_INVENTORY: NotificationPriority.IMPORTANT,

    NotificationType.CLEANING_COMPLETED: NotificationPriority.INFO,
    NotificationType.NEW_RESERVATION: NotificationPriority.INFO,
    NotificationType.PAYMENT_RECEIVED: NotificationPriority.INFO,
    NotificationType.RESERVATION_CANCELLED: NotificationPriority.INFO,
    NotificationType.BACKUP_COMPLETED: NotificationPriority.INFO,
}

# ──────────────────────────────────────────────
#  SIZES (Tailles de costume)
# ──────────────────────────────────────────────

# Gamme complète : 44 à 66 par pas de 2
ALL_SIZES = list(range(44, 68, 2))  # [44, 46, 48, ..., 66]

# Tailles régulières : 44-58
REGULAR_SIZES = list(range(44, 60, 2))  # [44, 46, 48, ..., 58]

# Grandes tailles : 58-66 (58 apparaît dans les deux)
BIG_SIZES = list(range(58, 68, 2))  # [58, 60, 62, 64, 66]

# ──────────────────────────────────────────────
#  PANTS LENGTH (Longueur de pantalon)
# ──────────────────────────────────────────────

PANTS_LENGTH_MIN_CM = 88
PANTS_LENGTH_MAX_CM = 120
PANTS_LENGTH_DEFAULT_CM = 120  # Pantalon neuf, non modifié

# Matching priorities (scores)
MATCH_SCORE_EXACT = 100  # Priority 1: Longueur exacte
MATCH_SCORE_CLOSE = 95  # Priority 2: |diff| <= 2cm
MATCH_SCORE_CAN_SHORTEN = 70  # Priority 3: current > requested
MATCH_SCORE_UNMODIFIED = 50  # Priority 4: current == 120cm (neuf)
MATCH_CLOSE_THRESHOLD_CM = 2  # Seuil pour "close match"

# ──────────────────────────────────────────────
#  PHONE VALIDATION (Algérie)
# ──────────────────────────────────────────────

PHONE_PREFIX = "+213"
PHONE_PATTERN = r"^\+213[567]\d{8}$"
PHONE_DISPLAY_FORMAT = "+213 {0} {1} {2} {3} {4}"

# ──────────────────────────────────────────────
#  CURRENCY
# ──────────────────────────────────────────────

CURRENCY_SYMBOL = "DA"
CURRENCY_CODE = "DZD"

# ──────────────────────────────────────────────
#  PHOTO
# ──────────────────────────────────────────────

SUPPORTED_PHOTO_FORMATS = ["jpg", "jpeg", "png", "webp", "gif"]
PHOTO_PATH_PATTERN = "data/photos/series_{series_id}_photo.{ext}"

# ──────────────────────────────────────────────
#  CLEANING
# ──────────────────────────────────────────────

DEFAULT_CLEANING_DURATION_HOURS = 24

# ──────────────────────────────────────────────
#  BACKUP
# ──────────────────────────────────────────────

BACKUP_NAME_PATTERN = "costume_rental_backup_{timestamp}.zip"

# ──────────────────────────────────────────────
#  NOTIFICATION CATEGORIES
# ──────────────────────────────────────────────

NOTIFICATION_CATEGORIES = {
    "critical": "🔴 Critique",
    "important": "🟡 Important",
    "info": "🔵 Information",
}
