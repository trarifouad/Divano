"""
test_confirmation_dialog.py
---------------------------
Run with: python test_confirmation_dialog.py
"""

import sys
from PyQt6.QtWidgets import QApplication

app = QApplication(sys.argv)

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt

from ui.widgets.action_buttons import Btn
from ui.widgets.confirmation_dialog import (
    ConfirmationDialog,
    confirm_delete,
    confirm_damaged,
    confirm_cleaning,
)


class TestWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ConfirmationDialog — Test")
        self.setStyleSheet("background: #F5F5F5;")
        self.setMinimumWidth(500)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # ── Section: Convenience functions ────────────────────
        self._section(layout, "Convenience Functions")

        row1 = QHBoxLayout()
        row1.setSpacing(10)

        b1 = Btn("confirm_delete()",   "fa5s.trash-alt",            "danger")
        b2 = Btn("confirm_damaged()",  "fa5s.exclamation-triangle", "warning")
        b3 = Btn("confirm_cleaning()", "fa5s.broom",                "primary")

        b1.clicked.connect(self._test_confirm_delete)
        b2.clicked.connect(self._test_confirm_damaged)
        b3.clicked.connect(self._test_confirm_cleaning)

        row1.addWidget(b1)
        row1.addWidget(b2)
        row1.addWidget(b3)
        row1.addStretch()
        layout.addLayout(row1)

        # ── Section: Direct ConfirmationDialog ────────────────
        self._section(layout, "Direct ConfirmationDialog — all types")

        row2 = QHBoxLayout()
        row2.setSpacing(10)

        b4 = Btn("Danger",  "fa5s.trash-alt",            "danger")
        b5 = Btn("Warning", "fa5s.exclamation-triangle", "warning")
        b6 = Btn("Primary", "fa5s.check-circle",         "primary")

        b4.clicked.connect(self._test_danger)
        b5.clicked.connect(self._test_warning)
        b6.clicked.connect(self._test_primary)

        row2.addWidget(b4)
        row2.addWidget(b5)
        row2.addWidget(b6)
        row2.addStretch()
        layout.addLayout(row2)

        # ── Section: With / without detail text ───────────────
        self._section(layout, "With and without detail text")

        row3 = QHBoxLayout()
        row3.setSpacing(10)

        b7 = Btn("With detail",    "fa5s.align-left", "secondary")
        b8 = Btn("Without detail", "fa5s.minus-circle", "secondary")

        b7.clicked.connect(self._test_with_detail)
        b8.clicked.connect(self._test_no_detail)

        row3.addWidget(b7)
        row3.addWidget(b8)
        row3.addStretch()
        layout.addLayout(row3)

        # ── Section: Long text ─────────────────────────────────
        self._section(layout, "Long message text")

        b9 = Btn("Long message", "fa5s.text-width", "secondary")
        b9.clicked.connect(self._test_long_text)
        layout.addWidget(b9)

        # ── Result label ───────────────────────────────────────
        self.result_label = QLabel("→ Click a button to test a dialog")
        self.result_label.setFont(QFont("Segoe UI", 11))
        self.result_label.setStyleSheet(
            "color: #6C757D; background: white; border: 1px solid #DEE2E6;"
            "border-radius: 6px; padding: 10px 16px;"
        )
        layout.addStretch()
        layout.addWidget(self.result_label)

    def _section(self, layout, title):
        lbl = QLabel(title)
        lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        lbl.setStyleSheet(
            "color: #1C2C55; border-bottom: 2px solid #1C2C55;"
            "padding-bottom: 4px; background: transparent;"
        )
        layout.addWidget(lbl)

    def _show(self, confirmed: bool, action: str):
        if confirmed:
            self.result_label.setText(f"✅  '{action}' → Confirmed")
            self.result_label.setStyleSheet(
                "color: #28A745; background: #F0FFF4; border: 1px solid #28A745;"
                "border-radius: 6px; padding: 10px 16px; font-weight: 600;"
            )
        else:
            self.result_label.setText(f"❌  '{action}' → Cancelled")
            self.result_label.setStyleSheet(
                "color: #DC3545; background: #FFF5F5; border: 1px solid #DC3545;"
                "border-radius: 6px; padding: 10px 16px; font-weight: 600;"
            )

    # ── Convenience function tests ─────────────────────────────
    def _test_confirm_delete(self):
        result = confirm_delete(
            "Classic Navy Blue",
            "This will permanently delete all 18 pieces in this series.",
            parent=self
        )
        self._show(result, "confirm_delete")

    def _test_confirm_damaged(self):
        result = confirm_damaged("s15v46", parent=self)
        self._show(result, "confirm_damaged")

    def _test_confirm_cleaning(self):
        result = confirm_cleaning("ch1cM", parent=self)
        self._show(result, "confirm_cleaning")

    # ── Direct dialog tests ────────────────────────────────────
    def _test_danger(self):
        dlg = ConfirmationDialog(
            title="Delete Reservation",
            message="Delete reservation #567 for Ahmed Benali?",
            detail="All payment records linked to this reservation will also be removed.",
            confirm_text="Delete",
            confirm_type="danger",
            parent=self
        )
        self._show(dlg.exec() == dlg.DialogCode.Accepted, "danger dialog")

    def _test_warning(self):
        dlg = ConfirmationDialog(
            title="Mark as Damaged",
            message="Mark piece s15v46 as damaged?",
            detail="The piece will be removed from available inventory until repaired.",
            confirm_text="Mark Damaged",
            confirm_type="warning",
            parent=self
        )
        self._show(dlg.exec() == dlg.DialogCode.Accepted, "warning dialog")

    def _test_primary(self):
        dlg = ConfirmationDialog(
            title="Confirm Return",
            message="Mark reservation #567 as returned?",
            detail="All pieces will be moved to the cleaning queue automatically.",
            confirm_text="Confirm Return",
            confirm_type="primary",
            parent=self
        )
        self._show(dlg.exec() == dlg.DialogCode.Accepted, "primary dialog")

    # ── Detail text tests ──────────────────────────────────────
    def _test_with_detail(self):
        dlg = ConfirmationDialog(
            title="Cancel Reservation",
            message="Cancel reservation #890?",
            detail="The client has already paid 3,000 DA. You will need to process a refund manually.",
            confirm_text="Cancel Reservation",
            confirm_type="danger",
            parent=self
        )
        self._show(dlg.exec() == dlg.DialogCode.Accepted, "with detail")

    def _test_no_detail(self):
        dlg = ConfirmationDialog(
            title="Remove Photo",
            message="Remove this photo from the series?",
            confirm_text="Remove",
            confirm_type="danger",
            parent=self
        )
        self._show(dlg.exec() == dlg.DialogCode.Accepted, "without detail")

    # ── Long text test ─────────────────────────────────────────
    def _test_long_text(self):
        dlg = ConfirmationDialog(
            title="Deactivate Client",
            message="Deactivate 'Ahmed Benali' (0555-12-34-56)?",
            detail=(
                "This client has 12 reservations on record and an outstanding balance of 4,500 DA. "
                "Deactivating will hide them from search results but all reservation and payment "
                "history will be preserved. You can reactivate this client at any time from the archive."
            ),
            confirm_text="Deactivate",
            confirm_type="warning",
            parent=self
        )
        self._show(dlg.exec() == dlg.DialogCode.Accepted, "long text")


window = TestWindow()
window.resize(520, 480)
window.show()

sys.exit(app.exec())