"""
Application Constants
Size ranges, colors, statuses, and other fixed values
"""

# Piece Statuses
STATUS_AVAILABLE = "available"
STATUS_RESERVED = "reserved"
STATUS_RENTED = "rented"
STATUS_CLEANING = "cleaning"
STATUS_MAINTENANCE = "maintenance"
STATUS_RETIRED = "retired"

PIECE_STATUSES = [
    STATUS_AVAILABLE,
    STATUS_RESERVED,
    STATUS_RENTED,
    STATUS_CLEANING,
    STATUS_MAINTENANCE,
    STATUS_RETIRED,
]

# Reservation Statuses
RESERVATION_PENDING = "pending"
RESERVATION_CONFIRMED = "confirmed"
RESERVATION_ACTIVE = "active"
RESERVATION_COMPLETED = "completed"
RESERVATION_CANCELLED = "cancelled"

RESERVATION_STATUSES = [
    RESERVATION_PENDING,
    RESERVATION_CONFIRMED,
    RESERVATION_ACTIVE,
    RESERVATION_COMPLETED,
    RESERVATION_CANCELLED,
]

# Payment Statuses
PAYMENT_PENDING = "pending"
PAYMENT_PARTIAL = "partial"
PAYMENT_PAID = "paid"
PAYMENT_REFUNDED = "refunded"

PAYMENT_STATUSES = [
    PAYMENT_PENDING,
    PAYMENT_PARTIAL,
    PAYMENT_PAID,
    PAYMENT_REFUNDED,
]

# Payment Methods
PAYMENT_CASH = "cash"
PAYMENT_CARD = "card"
PAYMENT_TRANSFER = "transfer"
PAYMENT_CHECK = "check"

PAYMENT_METHODS = [
    PAYMENT_CASH,
    PAYMENT_CARD,
    PAYMENT_TRANSFER,
    PAYMENT_CHECK,
]

# Size Ranges
SIZES = ["XS", "S", "M", "L", "XL", "XXL", "XXXL"]

# Age Categories
AGE_BABY = "baby"
AGE_CHILD = "child"
AGE_TEEN = "teen"
AGE_ADULT = "adult"

AGE_CATEGORIES = [
    AGE_BABY,
    AGE_CHILD,
    AGE_TEEN,
    AGE_ADULT,
]

# Common Colors
COLORS = [
    "Black",
    "White",
    "Red",
    "Blue",
    "Green",
    "Yellow",
    "Orange",
    "Purple",
    "Pink",
    "Brown",
    "Gray",
    "Beige",
    "Navy",
    "Maroon",
    "Gold",
    "Silver",
    "Multicolor",
]

# Costume Types
COSTUME_TYPES = [
    "Traditional",
    "Modern",
    "Fantasy",
    "Historical",
    "Superhero",
    "Animal",
    "Profession",
    "Cultural",
    "Seasonal",
    "Other",
]

# Cleaning Types
CLEANING_STANDARD = "standard"
CLEANING_DEEP = "deep"
CLEANING_EXPRESS = "express"

CLEANING_TYPES = [
    CLEANING_STANDARD,
    CLEANING_DEEP,
    CLEANING_EXPRESS,
]

# Phone Prefix (Algeria)
PHONE_PREFIX = "+213"

# Currency
CURRENCY_SYMBOL = "DA"  # Algerian Dinar
CURRENCY_CODE = "DZD"
