# ui/widgets/__init__.py

from .sidebar import Sidebar
from .nav_button import NavButton
from .status_badge import StatusBadge
from .top_bar import TopBar
from .empty_state import EmptyState
from .confirmation_dialog import ConfirmationDialog, confirm_delete, confirm_damaged, confirm_cleaning
from .data_table import (
    DataTable,
    TableHeader,
    TableRow,
    AvailabilityBadge,
    StatChip,
    StatsBar,
)
from .action_buttons import (
    Btn,
    IconBtn,
    Footer,
    ClientActions,
    SeriesActions,
    PieceActions,
    ReservationActions,
    PaymentActions,
    CleaningActions,
    btn_new_reservation,
    btn_add_client,
    btn_add_series,
    btn_add_piece,
    btn_record_payment,
    btn_check_in,
    btn_check_out,
    btn_extend,
    btn_cancel_res,
    btn_refund,          # FIX: was missing from exports
    btn_export_pdf,
    btn_print,
    btn_backup,
    btn_restore,
    btn_save_settings,
    btn_export_csv,
)

__all__ = [
    # Core widgets
    "Sidebar",
    "NavButton",
    "StatusBadge",
    "TopBar",
    "EmptyState",
    "ConfirmationDialog",
    "confirm_delete",
    "confirm_damaged",
    "confirm_cleaning",
    # Data table components
    "DataTable",
    "TableHeader",
    "TableRow",
    "AvailabilityBadge",
    "StatChip",
    "StatsBar",
    # Buttons
    "Btn",
    "IconBtn",
    "Footer",
    "ClientActions",
    "SeriesActions",
    "PieceActions",
    "ReservationActions",
    "PaymentActions",
    "CleaningActions",
    "btn_new_reservation",
    "btn_add_client",
    "btn_add_series",
    "btn_add_piece",
    "btn_record_payment",
    "btn_check_in",
    "btn_check_out",
    "btn_extend",
    "btn_cancel_res",
    "btn_refund",        # FIX: was missing from __all__
    "btn_export_pdf",
    "btn_print",
    "btn_backup",
    "btn_restore",
    "btn_save_settings",
    "btn_export_csv",
]