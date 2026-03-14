"""
payment_dialog.py
-----------------
Record a payment against a reservation.

Extends _BaseFormDialog to inherit:
  - Blue gradient header with icon + title
  - Scrollable card body
  - Footer with Cancel / Save buttons
  - All input QSS rules (_BaseFormDialog QDoubleSpinBox, QComboBox, QTextEdit)
  - form_card, form_label, form_section_title, form_divider object names

Constructor:
    PaymentDialog(
        reservation_id : int,
        total_price    : float  = 0.0,   # fills the summary strip
        total_paid     : float  = 0.0,
        parent         = None,
    )

On accept, call  get_data()  to retrieve the validated payload dict.
"""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QHBoxLayout, QVBoxLayout, QLabel, QFrame, QWidget,
    QButtonGroup, QPushButton,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor

import qtawesome as qta

from ui.views.inventory.inventory_forms import (
    _BaseFormDialog, _label, _section_title, _divider,
)


# ── Design tokens (matches planv3.md / style.qss) ─────────────────────────
_PRIMARY = "#1C2C55"
_SUCCESS = "#28A745"
_DANGER  = "#DC3545"
_ORANGE  = "#FD7E14"
_MUTED   = "#6C757D"


def _money(amount: float) -> str:
    """Format a float as a readable DZD amount."""
    return f"{amount:,.0f} DZD"


class PaymentDialog(_BaseFormDialog):
    """
    Record a new payment for a reservation.

    Layout
    ──────
    Header  : "Record Payment"  (fa5s.dollar-sign, primary gradient)
    Card 1  : Reservation summary  (Total · Paid · Remaining — read-only)
    Card 2  : Payment fields       (Amount · Type · Method · Notes)
    Footer  : Cancel  |  Save Payment
    """

    def __init__(
        self,
        reservation_id: int,
        total_price:    float = 0.0,
        total_paid:     float = 0.0,
        parent=None,
    ):
        self._reservation_id = reservation_id
        self._total_price    = float(total_price)
        self._total_paid     = float(total_paid)
        self._remaining      = max(self._total_price - self._total_paid, 0.0)


        super().__init__(
            title    = "Record Payment",
            subtitle = f"Reservation #{reservation_id}",
            icon     = "fa5s.dollar-sign",
            width    = 500,
            parent   = parent,
        )
        # Set the save button label to 'Save Payment'
        if self._submit_button is not None:
            self._submit_button.setText("Save Payment")

    # ──────────────────────────────────────────────────────────────────────
    #  FORM BUILDER
    # ──────────────────────────────────────────────────────────────────────

    def _build_form(self):
        # ── Card 1: Reservation Summary ───────────────────────────────────
        card1, inner1 = self._card()
        inner1.addWidget(_section_title("Reservation Summary"))
        inner1.addWidget(_divider())
        inner1.addWidget(self._build_summary_strip())
        self._body.addWidget(card1)

        # ── Card 2: Payment Details ───────────────────────────────────────
        card2, inner2 = self._card()
        inner2.addWidget(_section_title("Payment Details"))
        inner2.addWidget(_divider())

        # Amount
        inner2.addWidget(_label("Amount (DZD)", required=True))
        self._amount = self._dspin(
            min_v=0,
            max_v=max(self._remaining, self._total_price, 999_999),
            value=self._remaining,
            suffix="DZD",
        )
        self._amount.valueChanged.connect(self._on_amount_changed)
        inner2.addWidget(self._amount)

        # Remaining label (live update)
        self._remaining_lbl = QLabel()
        self._remaining_lbl.setObjectName("form_hint")
        self._remaining_lbl.setFont(QFont("Poppins", 10))
        inner2.addWidget(self._remaining_lbl)
        self._refresh_remaining_label(self._remaining)

        inner2.addSpacing(4)


        # (Payment Type removed)
        inner2.addSpacing(4)

        # Payment Method
        inner2.addWidget(_label("Payment Method", required=True))
        self._method_group, method_row = self._build_method_toggle()
        inner2.addLayout(method_row)

        inner2.addSpacing(4)

        # Notes
        inner2.addWidget(_label("Notes (Optional)"))
        self._notes = self._textarea(
            "Reference number, transaction ID, or any additional info…",
            height=72,
        )
        inner2.addWidget(self._notes)

        self._body.addWidget(card2)

    # ──────────────────────────────────────────────────────────────────────
    #  SUMMARY STRIP
    # ──────────────────────────────────────────────────────────────────────

    def _build_summary_strip(self) -> QWidget:
        """Three stat columns: Total · Paid · Remaining."""
        strip = QWidget()
        strip.setStyleSheet("background: transparent;")
        lay = QHBoxLayout(strip)
        lay.setContentsMargins(0, 8, 0, 4)
        lay.setSpacing(0)

        items = [
            ("Total",     _money(self._total_price), _PRIMARY),
            ("Paid",      _money(self._total_paid),  _SUCCESS),
            ("Remaining", _money(self._remaining),   _DANGER if self._remaining > 0 else _SUCCESS),
        ]

        for i, (lbl_text, value_text, color) in enumerate(items):
            # Vertical separator between columns
            if i > 0:
                sep = QFrame()
                sep.setFrameShape(QFrame.Shape.VLine)
                sep.setObjectName("detail_divider")
                sep.setFixedWidth(1)
                lay.addWidget(sep)

            col = QVBoxLayout()
            col.setSpacing(2)
            col.setAlignment(Qt.AlignmentFlag.AlignCenter)

            v = QLabel(value_text)
            v.setFont(QFont("Poppins", 14, QFont.Weight.ExtraBold))
            v.setAlignment(Qt.AlignmentFlag.AlignCenter)
            # Runtime-conditional color — justified inline style exception per spec
            v.setStyleSheet(f"color: {color}; background: transparent;")

            l = QLabel(lbl_text.upper())
            l.setObjectName("detail_stat_label")
            l.setAlignment(Qt.AlignmentFlag.AlignCenter)

            col.addWidget(v)
            col.addWidget(l)
            lay.addLayout(col, 1)

        return strip

    # ──────────────────────────────────────────────────────────────────────
    #  TOGGLE BUTTON GROUPS
    # ──────────────────────────────────────────────────────────────────────

    # (Payment type toggle removed)

    def _build_method_toggle(self) -> tuple[QButtonGroup, QHBoxLayout]:
        """Cash / Mobile Transfer pill toggle."""
        options = [
            ("💵  Cash",   "cash"),
            ("📱  Mobile", "mobile"),
        ]
        group = QButtonGroup(self)
        group.setExclusive(True)
        row = QHBoxLayout()
        row.setSpacing(0)

        for i, (label, value) in enumerate(options):
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.setProperty("_val", value)
            btn.setObjectName("res_form_method_btn")
            btn.setFixedHeight(40)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            group.addButton(btn, i)
            row.addWidget(btn)

        group.button(0).setChecked(True)  # Cash default
        return group, row

    # ──────────────────────────────────────────────────────────────────────
    #  LIVE REMAINING LABEL
    # ──────────────────────────────────────────────────────────────────────

    def _on_amount_changed(self, value: float):
        after_payment = self._remaining - value
        self._refresh_remaining_label(after_payment)

    def _refresh_remaining_label(self, after_payment: float):
        if after_payment < 0:
            self._remaining_lbl.setText(
                f"⚠  Overpayment of {_money(abs(after_payment))}"
            )
            self._remaining_lbl.setObjectName("form_hint_error")
        elif after_payment == 0:
            self._remaining_lbl.setText("✓  Fully paid after this payment")
            self._remaining_lbl.setObjectName("form_hint")
            self._remaining_lbl.setStyleSheet("color: #28A745; background: transparent;")
        else:
            self._remaining_lbl.setText(
                f"Remaining after payment: {_money(after_payment)}"
            )
            self._remaining_lbl.setObjectName("form_hint")
            self._remaining_lbl.setStyleSheet("")

        # Force QSS re-evaluation after object name change
        self._remaining_lbl.style().unpolish(self._remaining_lbl)
        self._remaining_lbl.style().polish(self._remaining_lbl)

    # ──────────────────────────────────────────────────────────────────────
    #  VALIDATION & SAVE
    # ──────────────────────────────────────────────────────────────────────

    def _on_save(self):
        amount = self._amount.value()

        if amount <= 0:
            self._amount.setStyleSheet(
                "QDoubleSpinBox { border-color: #DC3545; }"
            )
            return

        self._amount.setStyleSheet("")

        self.saved.emit(self.get_data())
        self.accept()

    # ──────────────────────────────────────────────────────────────────────
    #  PUBLIC API
    # ──────────────────────────────────────────────────────────────────────

    def get_data(self) -> dict:
        """
        Returns validated payload dict ready for the API:
            reservation_id  : int
            amount          : float
            payment_method  : "cash" | "mobile"
            notes           : str
        """
        method_btn = self._method_group.checkedButton()
        return {
            "reservation_id": self._reservation_id,
            "amount":         float(self._amount.value()),
            "payment_method": method_btn.property("_val") if method_btn else "cash",
            "notes":          self._notes.toPlainText().strip(),
        }