from enum import Enum
from .enums import UserRole


class Permission(Enum):
    # ── Clients ──────────────────
    CREATE_CLIENT = "create_client"
    EDIT_CLIENT = "edit_client"
    DELETE_CLIENT = "delete_client"

    # ── Inventory ─────────────────
    CREATE_SERIES = "create_series"
    EDIT_PIECE = "edit_piece"
    MARK_DAMAGED = "mark_damaged"

    # ── Reservations ──────────────
    CREATE_RESERVATION = "create_reservation"
    EDIT_RESERVATION = "edit_reservation"
    CANCEL_RESERVATION = "cancel_reservation"
    DELETE_RESERVATION = "delete_reservation"

    # ── Payments ──────────────────
    RECORD_PAYMENT = "record_payment"
    ISSUE_REFUND = "issue_refund"

    # ── Reports ───────────────────
    VIEW_REPORTS = "view_reports"
    EXPORT_REPORTS = "export_reports"

    # ── System (Owner only) ───────
    MANAGE_EMPLOYEES = "manage_employees"
    ACCESS_SETTINGS = "access_settings"


ROLE_PERMISSIONS = {
    UserRole.OWNER: {
        # Owner gets EVERYTHING
        Permission.CREATE_CLIENT,
        Permission.EDIT_CLIENT,
        Permission.DELETE_CLIENT,
        Permission.CREATE_SERIES,
        Permission.EDIT_PIECE,
        Permission.MARK_DAMAGED,
        Permission.CREATE_RESERVATION,
        Permission.EDIT_RESERVATION,
        Permission.CANCEL_RESERVATION,
        Permission.DELETE_RESERVATION,
        Permission.RECORD_PAYMENT,
        Permission.ISSUE_REFUND,
        Permission.VIEW_REPORTS,
        Permission.EXPORT_REPORTS,
        Permission.MANAGE_EMPLOYEES,
        Permission.ACCESS_SETTINGS,
    },
    UserRole.EMPLOYEE: {
        # employee gets day-to-day operations only
        Permission.CREATE_CLIENT,
        Permission.EDIT_CLIENT,
        Permission.CREATE_RESERVATION,
        Permission.EDIT_RESERVATION,
        Permission.RECORD_PAYMENT,
        Permission.VIEW_REPORTS,
        Permission.MARK_DAMAGED,
        # ❌ NO: DELETE_CLIENT, CANCEL_RESERVATION, ISSUE_REFUND
        # ❌ NO: MANAGE_EMPLOYEES, ACCESS_SETTINGS, EXPORT_REPORTS
    },
}


def has_permission(role: UserRole, permission: Permission) -> bool:
    """Check if a role has a specific permission"""
    return permission in ROLE_PERMISSIONS.get(role, set())
