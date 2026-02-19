"""
confirmation_dialog.py
----------------------
Reusable confirmation dialog for destructive actions (delete, mark damaged, etc.)
Blocks interaction until user confirms or cancels.

Usage:
    # Simple delete confirmation
    dlg = ConfirmationDialog(
        title="Delete Series",
        message="Are you sure you want to delete 'Classic Navy Blue'?",
        detail="This will permanently delete all 18 pieces in this series.",
        confirm_text="Delete",
        confirm_type="danger",
        parent=self
    )
    if dlg.exec() == QDialog.DialogCode.Accepted:
        self.delete_series(series_id)

    # Warning confirmation (e.g. mark damaged)
    dlg = ConfirmationDialog(
        title="Mark as Damaged",
        message="Mark piece s15v46 as damaged?",
        confirm_text="Mark Damaged",
        confirm_type="warning",
        parent=self
    )
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout,
    QLabel, QFrame, QWidget
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from ui.widgets.action_buttons import Btn


# ── Icon + strip color per type ─────────────────────────────────────────────
TYPE_CONFIG = {
    "danger":  {"strip": "#DC3545", "icon": "fa5s.trash-alt",           "emoji": "🗑️"},
    "warning": {"strip": "#FFC107", "icon": "fa5s.exclamation-triangle", "emoji": "⚠️"},
    "primary": {"strip": "#1F4788", "icon": "fa5s.check-circle",         "emoji": "✅"},
}


class ConfirmationDialog(QDialog):
    """
    Modal confirmation dialog.

    Args:
        title (str):        Dialog window title
        message (str):      Main bold question text
        detail (str):       Optional smaller explanation text below message
        confirm_text (str): Text for confirm button (default: "Confirm")
        confirm_type (str): Button style — "danger" | "warning" | "primary"
        icon (str):         QtAwesome icon override (uses type default if empty)
        parent:             Parent widget
    """

    def __init__(
        self,
        title: str = "Confirm Action",
        message: str = "Are you sure?",
        detail: str = "",
        confirm_text: str = "Confirm",
        confirm_type: str = "danger",
        icon: str = "",
        parent=None
    ):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.WindowTitleHint)
        self.setModal(True)
        self.setFixedWidth(420)
        self.setStyleSheet("QDialog { background: #FFFFFF; }")

        cfg = TYPE_CONFIG.get(confirm_type, TYPE_CONFIG["danger"])
        icon_name = icon or cfg["icon"]

        self._build_ui(message, detail, confirm_text, confirm_type, icon_name, cfg["strip"])

    def _build_ui(self, message, detail, confirm_text, confirm_type, icon_name, strip_color):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ── Colored top strip ──────────────────────────────────────────────
        strip = QFrame()
        strip.setFixedHeight(5)
        strip.setStyleSheet(f"background: {strip_color}; border: none;")
        layout.addWidget(strip)

        # ── Content area ───────────────────────────────────────────────────
        content = QWidget()
        content.setStyleSheet("background: white;")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(28, 24, 28, 20)
        content_layout.setSpacing(10)

        # Icon + message row
        msg_row = QHBoxLayout()
        msg_row.setSpacing(14)
        msg_row.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Icon using Btn as icon-only display (non-clickable, transparent)
        import qtawesome as qta
        icon_label = QLabel()
        icon_label.setPixmap(
            qta.icon(icon_name, color=strip_color).pixmap(28, 28)
        )
        icon_label.setFixedWidth(36)
        icon_label.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
        icon_label.setStyleSheet("background: transparent;")

        msg_label = QLabel(message)
        msg_label.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        msg_label.setStyleSheet("color: #212529; background: transparent;")
        msg_label.setWordWrap(True)

        msg_row.addWidget(icon_label)
        msg_row.addWidget(msg_label, 1)
        content_layout.addLayout(msg_row)

        # Detail text (optional)
        if detail:
            detail_label = QLabel(detail)
            detail_label.setFont(QFont("Segoe UI", 11))
            detail_label.setStyleSheet("color: #6C757D; background: transparent;")
            detail_label.setWordWrap(True)
            detail_label.setContentsMargins(50, 0, 0, 0)
            content_layout.addWidget(detail_label)

        layout.addWidget(content)

        # ── Divider ────────────────────────────────────────────────────────
        divider = QFrame()
        divider.setFrameShape(QFrame.Shape.HLine)
        divider.setStyleSheet("background: #DEE2E6;")
        divider.setFixedHeight(1)
        layout.addWidget(divider)

        # ── Button row ─────────────────────────────────────────────────────
        btn_row = QWidget()
        btn_row.setStyleSheet("background: #F8F9FA;")
        btn_layout = QHBoxLayout(btn_row)
        btn_layout.setContentsMargins(20, 14, 20, 14)
        btn_layout.setSpacing(10)
        btn_layout.addStretch()

        cancel_btn  = Btn("Cancel",       "fa5s.times",  "secondary", parent=btn_row)
        confirm_btn = Btn(confirm_text,   icon_name,     confirm_type, parent=btn_row)

        cancel_btn.clicked.connect(self.reject)
        confirm_btn.clicked.connect(self.accept)

        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(confirm_btn)
        layout.addWidget(btn_row)

        self.adjustSize()


# ── Convenience functions ───────────────────────────────────────────────────

def confirm_delete(name: str, detail: str = "", parent=None) -> bool:
    """Show a delete confirmation and return True if confirmed."""
    dlg = ConfirmationDialog(
        title="Delete",
        message=f"Delete '{name}'?",
        detail=detail or "This action cannot be undone.",
        confirm_text="Delete",
        confirm_type="danger",
        parent=parent
    )
    return dlg.exec() == QDialog.DialogCode.Accepted


def confirm_damaged(piece_id: str, parent=None) -> bool:
    """Show a mark-as-damaged confirmation."""
    dlg = ConfirmationDialog(
        title="Mark as Damaged",
        message=f"Mark piece {piece_id} as damaged?",
        detail="The piece will be removed from available inventory until repaired.",
        confirm_text="Mark Damaged",
        confirm_type="warning",
        parent=parent
    )
    return dlg.exec() == QDialog.DialogCode.Accepted


def confirm_cleaning(piece_id: str, parent=None) -> bool:
    """Show a send-to-cleaning confirmation."""
    dlg = ConfirmationDialog(
        title="Send to Cleaning",
        message=f"Send piece {piece_id} to cleaning queue?",
        detail="The piece will be unavailable until cleaning is marked complete.",
        confirm_text="Send to Cleaning",
        confirm_type="primary",
        icon="fa5s.broom",
        parent=parent
    )
    return dlg.exec() == QDialog.DialogCode.Accepted


# ── Quick demo ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication, QVBoxLayout, QWidget

    app = QApplication(sys.argv)

    from ui.widgets.action_buttons import Btn

    window = QWidget()
    window.setWindowTitle("ConfirmationDialog — Demo")
    window.setStyleSheet("background: #F8F9FA;")
    layout = QVBoxLayout(window)
    layout.setContentsMargins(30, 30, 30, 30)
    layout.setSpacing(12)

    def show_delete():
        result = confirm_delete(
            "Classic Navy Blue",
            "This will permanently delete all 18 pieces in this series."
        )
        print("Delete confirmed:", result)

    def show_damaged():
        result = confirm_damaged("s15v46")
        print("Damaged confirmed:", result)

    def show_cleaning():
        result = confirm_cleaning("ch1cM")
        print("Cleaning confirmed:", result)

    layout.addWidget(Btn("Show Delete Dialog",       "fa5s.trash-alt",           "danger",  parent=window))
    layout.addWidget(Btn("Show Mark Damaged Dialog", "fa5s.exclamation-triangle","warning", parent=window))
    layout.addWidget(Btn("Show Send to Cleaning",    "fa5s.broom",               "primary", parent=window))

    # Connect after adding so window exists
    layout.itemAt(0).widget().clicked.connect(show_delete)
    layout.itemAt(1).widget().clicked.connect(show_damaged)
    layout.itemAt(2).widget().clicked.connect(show_cleaning)

    window.resize(350, 200)
    window.show()
    sys.exit(app.exec())