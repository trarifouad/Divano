"""
Date Utilities - Date overlaps, duration calculations
"""

from datetime import datetime, timedelta


def dates_overlap(
    start1: datetime, end1: datetime, start2: datetime, end2: datetime
) -> bool:
    """Check if two date ranges overlap"""
    return start1 < end2 and end1 > start2


def calculate_duration_days(start_date: datetime, end_date: datetime) -> int:
    """Calculate duration in days"""
    return (end_date - start_date).days


def calculate_duration_hours(start_date: datetime, end_date: datetime) -> int:
    """Calculate duration in hours"""
    return int((end_date - start_date).total_seconds() / 3600)


def is_late_return(expected_return: datetime, actual_return: datetime = None) -> bool:
    """Check if return is late"""
    if actual_return is None:
        actual_return = datetime.utcnow()

    return actual_return > expected_return


def calculate_late_hours(
    expected_return: datetime, actual_return: datetime = None
) -> int:
    """Calculate how many hours late"""
    if actual_return is None:
        actual_return = datetime.utcnow()

    if actual_return <= expected_return:
        return 0

    return int((actual_return - expected_return).total_seconds() / 3600)


def format_date(date: datetime) -> str:
    """Format date for display"""
    return date.strftime("%Y-%m-%d")


def format_datetime(date: datetime) -> str:
    """Format datetime for display"""
    return date.strftime("%Y-%m-%d %H:%M")


def parse_date(date_str: str) -> datetime:
    """Parse date string"""
    return datetime.strptime(date_str, "%Y-%m-%d")
