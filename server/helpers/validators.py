"""
Client Validators — Centralized validation & formatting for client data.
"""

import re
from typing import Optional


# ──────────────────────────────────────────────
#  PHONE VALIDATION & FORMATTING
# ──────────────────────────────────────────────

PHONE_REGEX = re.compile(r"^\+213[567]\d{8}$")


def validate_phone(phone: str) -> str:
    """Validate Algerian phone number format.

    Accepted format: +213[5|6|7]XXXXXXXX (12 chars total)
    Automatically strips spaces and dashes before validation.

    Returns:
        str: The cleaned phone number ready for storage.

    Raises:
        ValueError: If the phone number doesn't match the expected format.
    """
    cleaned = format_phone_storage(phone)
    if not PHONE_REGEX.match(cleaned):
        raise ValueError(
            f"Format de téléphone invalide : '{phone}'. "
            f"Attendu : +213 suivi de 5/6/7 puis 8 chiffres (ex: +213551234567)"
        )
    return cleaned


def format_phone_display(phone: str) -> str:
    """Format phone for display: +213551234567 → +213 5 55 12 34 56"""
    cleaned = phone.replace(" ", "").replace("-", "")
    p = cleaned.replace("+213", "")
    if len(p) == 9:
        return f"+213 {p[0]} {p[1:3]} {p[3:5]} {p[5:7]} {p[7:9]}"
    return phone


def format_phone_storage(phone: str) -> str:
    """Strip spaces and dashes for DB storage: +213 5 55 12 34 56 → +213551234567"""
    return phone.replace(" ", "").replace("-", "")


# ──────────────────────────────────────────────
#  NAME VALIDATION
# ──────────────────────────────────────────────


def validate_full_name(name: str) -> str:
    """Validate client full name.

    Rules:
        - Must be between 2 and 100 characters
        - Cannot be only whitespace
        - Extra whitespace is stripped/collapsed

    Returns:
        str: The cleaned name.

    Raises:
        ValueError: If the name doesn't meet the requirements.
    """
    if not name or not name.strip():
        raise ValueError("Le nom complet est requis.")

    cleaned = " ".join(name.split())  # collapse multiple spaces

    if len(cleaned) < 2:
        raise ValueError(
            f"Le nom doit contenir au moins 2 caractères (reçu: {len(cleaned)})."
        )
    if len(cleaned) > 100:
        raise ValueError(
            f"Le nom ne peut pas dépasser 100 caractères (reçu: {len(cleaned)})."
        )

    return cleaned
