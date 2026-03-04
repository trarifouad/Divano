"""
expense_form_dialog.py
----------------------
Add / Edit expense transaction dialog — extends _BaseFormDialog.

Fields:
  Card 1 — Transaction Details:
    • Date           (required, QLineEdit dd-mm-yyyy)
    • Amount         (required, QDoubleSpinBox DZD)
    • Category       (QComboBox: Rent, Utilities, Salaries, Supplies,
                      Cleaning, Maintenance, Transport, Marketing, Other)
  Card 2 — Additional:
    • Description    (optional textarea)
    • Payment Method (QComboBox: Cash, BaridiMob, CCP, Dahabia, Check, Other)
    • Reference      (optional QLineEdit — invoice / order ID)

On save emits  saved(dict)  with the expense data.
"""

from __future__ import annotations

from datetime import date

from PyQt6.QtWidgets import QHBoxLayout, QLabel
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from ui.views.inventory.inventory_forms import (
    _BaseFormDialog, _label, _section_title, _divider,
)


EXPENSE_CATEGORIES = [
    "Rent",
    "Utilities",
    "Salaries",
    "Supplies",
    "Cleaning Products",
    "Maintenance & Repairs",
    "Transport",
    "Marketing",
    "Tailor / Alterations",
    "Other",
]

PAYMENT_METHODS = [
    "Cash",
    "BaridiMob",
    "CCP",
    "Dahabia",
    "Check",
    "Other",
]


class ExpenseFormDialog(_BaseFormDialog):
    """
    Add / Edit Expense form.

    Emits ``saved(dict)`` on accept with keys:
        id, date, amount, category, description, payment_method, reference, type
    """

    def __init__(self, parent=None):
        self._edit_id: int | None = None
        super().__init__(
            title="Add New Expense",
            subtitle="Record a business expense",
            icon="fa5s.receipt",
            width=480,
            parent=parent,
        )

    # ────────────────────────────────────────────────────────────
    #  FORM
    # ────────────────────────────────────────────────────────────

    def _build_form(self):
        # ── Card 1: Transaction Details ──────────────────────────
        card, inner = self._card()
        inner.addWidget(_section_title("Transaction Details"))
        inner.addWidget(_divider())

        # Date + Amount row
        row = QHBoxLayout()
        row.setSpacing(16)

        # Date
        date_col = self._field_col(
            _label("Date", required=True),
            self._line(date.today().strftime("%d-%m-%Y")),
        )
        self._date = date_col["field"]
        self._date.setText(date.today().strftime("%d-%m-%Y"))
        row.addLayout(date_col["layout"], 1)

        # Amount
        amount_col = self._field_col(
            _label("Amount (DZD)", required=True),
            self._dspin(min_v=0, max_v=9999999, value=0, suffix="DZD"),
        )
        self._amount = amount_col["field"]
        row.addLayout(amount_col["layout"], 1)

        inner.addLayout(row)

        # Category
        inner.addWidget(_label("Category", required=True))
        self._category = self._combo(EXPENSE_CATEGORIES)
        inner.addWidget(self._category)

        self._body.addWidget(card)

        # ── Card 2: Additional ───────────────────────────────────
        card2, inner2 = self._card()
        inner2.addWidget(_section_title("Additional Information"))
        inner2.addWidget(_divider())

        # Description
        inner2.addWidget(_label("Description"))
        self._description = self._textarea("Enter transaction details…")
        inner2.addWidget(self._description)

        # Payment Method + Reference row
        row2 = QHBoxLayout()
        row2.setSpacing(16)

        method_col = self._field_col(
            _label("Payment Method"),
            self._combo(PAYMENT_METHODS),
        )
        self._method = method_col["field"]
        row2.addLayout(method_col["layout"], 1)

        ref_col = self._field_col(
            _label("Reference (Optional)"),
            self._line("Invoice / Order ID"),
        )
        self._reference = ref_col["field"]
        row2.addLayout(ref_col["layout"], 1)

        inner2.addLayout(row2)

        self._body.addWidget(card2)

    def _field_col(self, label_widget, field_widget) -> dict:
        """Helper to create a vertical label + field column layout."""
        from PyQt6.QtWidgets import QVBoxLayout
        col = QVBoxLayout()
        col.setSpacing(6)
        col.addWidget(label_widget)
        col.addWidget(field_widget)
        return {"layout": col, "field": field_widget}

    # ────────────────────────────────────────────────────────────
    #  SAVE
    # ────────────────────────────────────────────────────────────

    def _on_save(self):
        ok = True

        if not self._validate_required(self._date):
            ok = False

        if self._amount.value() <= 0:
            self._amount.setStyleSheet("QDoubleSpinBox { border-color: #DC3545; }")
            ok = False
        else:
            self._amount.setStyleSheet("")

        if not ok:
            return

        data = {
            "id": self._edit_id,
            "date": self._date.text().strip(),
            "amount": self._amount.value(),
            "category": self._category.currentText(),
            "description": self._description.toPlainText().strip(),
            "payment_method": self._method.currentText(),
            "reference": self._reference.text().strip(),
            "type": "expense",
        }

        self.saved.emit(data)
        self.accept()

    # ────────────────────────────────────────────────────────────
    #  EDIT MODE
    # ────────────────────────────────────────────────────────────

    def set_data(self, expense: dict):
        """Pre-fill fields for edit mode."""
        self._edit_id = expense.get("id")

        self.setWindowTitle("Edit Expense")
        for child in self.findChildren(QLabel):
            if child.objectName() == "form_header_title":
                child.setText("Edit Expense")
            elif child.objectName() == "form_header_subtitle":
                child.setText(f"Editing expense #{expense.get('id', '')}")

        self._date.setText(expense.get("date", ""))
        self._amount.setValue(expense.get("amount", 0))

        cat = expense.get("category", "")
        idx = self._category.findText(cat)
        if idx >= 0:
            self._category.setCurrentIndex(idx)

        self._description.setPlainText(expense.get("description", ""))

        method = expense.get("payment_method", "")
        midx = self._method.findText(method)
        if midx >= 0:
            self._method.setCurrentIndex(midx)

        self._reference.setText(expense.get("reference", ""))