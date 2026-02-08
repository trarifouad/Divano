"""
Formatters - Display IDs (s1v46), currency
"""

from config.constants import CURRENCY_SYMBOL


def format_piece_id(series_id: int, variant_number: int) -> str:
    """Format piece display ID like s1v46"""
    return f"s{series_id}v{variant_number}"


def format_currency(amount: float) -> str:
    """Format currency amount"""
    return f"{amount:,.2f} {CURRENCY_SYMBOL}"


def format_phone(phone: str) -> str:
    """Format phone number for display"""
    # Remove all non-digit characters except +
    cleaned = "".join(c for c in phone if c.isdigit() or c == "+")

    # Format as +213 XXX XXX XXX
    if len(cleaned) == 13 and cleaned.startswith("+213"):
        return f"{cleaned[:4]} {cleaned[4:7]} {cleaned[7:10]} {cleaned[10:]}"

    return phone


def format_client_name(first_name: str, last_name: str) -> str:
    """Format client full name"""
    return f"{first_name} {last_name}"


def format_percentage(value: float) -> str:
    """Format percentage"""
    return f"{value:.1f}%"
