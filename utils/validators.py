"""
Validators - Phone +213, email validation
"""

import re
from config.constants import PHONE_PREFIX


def validate_phone(phone: str) -> bool:
    """
    Validate Algerian phone number
    Format: +213XXXXXXXXX (total 13 characters)
    """
    if not phone:
        return False

    # Remove spaces and dashes
    phone = phone.replace(" ", "").replace("-", "")

    # Check if starts with +213
    if not phone.startswith(PHONE_PREFIX):
        return False

    # Check total length (should be 13: +213 + 9 digits)
    if len(phone) != 13:
        return False

    # Check if remaining characters are digits
    return phone[4:].isdigit()


def validate_email(email: str) -> bool:
    """Validate email address"""
    if not email:
        return False

    # Basic email regex
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return re.match(pattern, email) is not None


def validate_positive_number(value: float) -> bool:
    """Validate that a number is positive"""
    try:
        return float(value) > 0
    except (ValueError, TypeError):
        return False


def validate_date_range(start_date, end_date) -> bool:
    """Validate that end date is after start date"""
    return end_date > start_date
