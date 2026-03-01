"""
session.py
----------
Global in-memory session for the currently logged-in user.
Import Session anywhere in the app to read the current user.

Usage:
    from ui.components.session import Session

    Session.login(user_dict)     # called after successful auth
    Session.logout()             # called on logout button
    Session.current()            # → dict or None
    Session.is_owner()           # → bool
    Session.user_id()            # → int or None
    Session.display_name()       # → str
"""

from __future__ import annotations


class Session:
    _user: dict | None = None

    # ── Write ──────────────────────────────────────────────────────

    @classmethod
    def login(cls, user: dict) -> None:
        """Store the authenticated user dict (credentials stripped out)."""
        cls._user = {k: v for k, v in user.items() if k != "auth_value"}

    @classmethod
    def logout(cls) -> None:
        """Clear the session."""
        cls._user = None

    # ── Read ───────────────────────────────────────────────────────

    @classmethod
    def current(cls) -> dict | None:
        return cls._user

    @classmethod
    def is_logged_in(cls) -> bool:
        return cls._user is not None

    @classmethod
    def is_owner(cls) -> bool:
        return (cls._user is not None and
                cls._user.get("role") == "owner")

    @classmethod
    def is_employee(cls) -> bool:
        return (cls._user is not None and
                cls._user.get("role") == "employee")

    @classmethod
    def user_id(cls) -> int | None:
        return cls._user.get("user_id") if cls._user else None

    @classmethod
    def display_name(cls) -> str:
        return cls._user.get("full_name", "") if cls._user else ""

    @classmethod
    def role_label(cls) -> str:
        if cls._user is None:
            return ""
        return "Owner" if cls._user.get("role") == "owner" else "Employee"