"""
Financial Management View
=========================
Track income (from reservation payments) and expenses.

Uses the shared widget library:
  - DataTable / TableRow for the tables
  - StatsBar / StatChip for the summary strip
  - StatusBadge for Income / Expense type pills
  - EmptyState for no-data / no-results states
  - Filter tabs styled with #res_filter_tab
  - Btn for the "Add Expense" header button

Income rows are calculated from reservation payments.
Expenses can be added/edited via the ExpenseFormDialog.

Note: Search is handled externally by the TopBar widget.
      Call filter_by_text(text) to push search queries into this view.
"""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QButtonGroup, QPushButton,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCursor

from ui.widgets.action_buttons import Btn, IconBtn
from ui.widgets.data_table import DataTable, StatsBar
from ui.widgets.status_badge import StatusBadge
from ui.widgets.confirmation_dialog import confirm_delete

# ── Sample data (TODO: wire to API) ────────────────────────────────────────

SAMPLE_INCOME: list[dict] = [
    {
        "id": 1,
        "date": "28-02-2026",
        "description": "Reservation #R-1024 — Ahmed Ben Ali",
        "category": "Rental Payment",
        "amount": 15000,
        "method": "Cash",
        "reference": "R-1024",
        "type": "income",
    },
    {
        "id": 2,
        "date": "27-02-2026",
        "description": "Reservation #R-1023 — Mohamed Khelifi",
        "category": "Rental Payment",
        "amount": 8000,
        "method": "BaridiMob",
        "reference": "R-1023",
        "type": "income",
    },
    {
        "id": 3,
        "date": "26-02-2026",
        "description": "Reservation #R-1021 — Karim Boudiaf",
        "category": "Rental Payment",
        "amount": 22000,
        "method": "Cash",
        "reference": "R-1021",
        "type": "income",
    },
    {
        "id": 4,
        "date": "25-02-2026",
        "description": "Reservation #R-1019 — Sofiane Amrouche",
        "category": "Advance Payment",
        "amount": 5000,
        "method": "CCP",
        "reference": "R-1019",
        "type": "income",
    },
    {
        "id": 5,
        "date": "24-02-2026",
        "description": "Reservation #R-1017 — Yacine Brahimi",
        "category": "Rental Payment",
        "amount": 12000,
        "method": "Dahabia",
        "reference": "R-1017",
        "type": "income",
    },
]

SAMPLE_EXPENSES: list[dict] = [
    {
        "id": 101,
        "date": "28-02-2026",
        "description": "Monthly rent for shop",
        "category": "Rent",
        "amount": 35000,
        "method": "CCP",
        "reference": "INV-2026-02",
        "type": "expense",
    },
    {
        "id": 102,
        "date": "27-02-2026",
        "description": "Dry cleaning supplies",
        "category": "Cleaning Products",
        "amount": 4500,
        "method": "Cash",
        "reference": "",
        "type": "expense",
    },
    {
        "id": 103,
        "date": "25-02-2026",
        "description": "Electricity bill — February",
        "category": "Utilities",
        "amount": 6200,
        "method": "CCP",
        "reference": "ELEC-0226",
        "type": "expense",
    },
    {
        "id": 104,
        "date": "23-02-2026",
        "description": "Tailor alteration — 3 costumes",
        "category": "Tailor / Alterations",
        "amount": 3000,
        "method": "Cash",
        "reference": "",
        "type": "expense",
    },
    {
        "id": 105,
        "date": "20-02-2026",
        "description": "Transport — supplier delivery",
        "category": "Transport",
        "amount": 2500,
        "method": "Cash",
        "reference": "",
        "type": "expense",
    },
]


def _format_amount(amount: float, txn_type: str = "") -> str:
    """Format amount as DZD with sign."""
    formatted = f"{amount:,.0f} DZD"
    if txn_type == "income":
        return f"+{formatted}"
    elif txn_type == "expense":
        return f"-{formatted}"
    return formatted


class FinancialView(QWidget):
    """Financial management view: income (from payments) + expenses.

    Uses shared DataTable widgets, StatsBar, StatusBadge.
    Search is driven externally via filter_by_text() from the TopBar.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("view_content")

        self._income: list[dict] = list(SAMPLE_INCOME)
        self._expenses: list[dict] = list(SAMPLE_EXPENSES)
        self._active_filter = "all"
        self._search_text = ""

        self._build_ui()
        self._apply_filters()

    # ────────────────────────────────────────────────────────────
    #  UI BUILD
    # ────────────────────────────────────────────────────────────

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(32, 24, 32, 32)
        root.setSpacing(0)

        # ── Header ──────────────────────────────────────────────
        root.addWidget(self._build_header())
        root.addSpacing(20)

        # ── Stats bar ──────────────────────────────────────────
        root.addWidget(self._build_stats_bar())
        root.addSpacing(16)

        # ── Filter tabs ────────────────────────────────────────
        root.addWidget(self._build_filter_bar())
        root.addSpacing(20)

        # ── Transactions table ─────────────────────────────────
        self._table = DataTable()
        self._table.set_header([
            ("Date", 2),
            ("Description", 4),
            ("Category", 2),
            ("Amount", 2),
            ("Method", 2),
            ("Type", 2),
            ("Actions", 2),
        ])
        root.addWidget(self._table, 1)

    # ── Header ──

    def _build_header(self) -> QWidget:
        w = QWidget()
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)
        lay.addStretch()

        self._add_expense_btn = Btn(
            "Add Expense", "fa5s.minus-circle", "danger", size=38
        )
        self._add_expense_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self._add_expense_btn.clicked.connect(self._on_add_expense)
        lay.addWidget(self._add_expense_btn)
        return w

    # ── Stats Bar ──

    def _build_stats_bar(self) -> QWidget:
        self._stats = StatsBar()
        self._stats.add_stat("total_income",  "#28A745", "Total Income")
        self._stats.add_stat("total_expense", "#DC3545", "Total Expenses")
        self._stats.add_stat("net_balance",   "#1C2C55", "Net Balance")
        self._stats.add_stat("transactions",  "#6C757D", "Transactions")
        return self._stats

    # ── Filter Tabs ──

    def _build_filter_bar(self) -> QWidget:
        w = QWidget()
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        self._tab_group = QButtonGroup(self)
        self._tab_group.setExclusive(True)
        self._tabs: dict[str, QPushButton] = {}

        for key, label in [
            ("all", "All Transactions"),
            ("income", "Income"),
            ("expense", "Expenses"),
        ]:
            btn = QPushButton(f"  {label}  ")
            btn.setCheckable(True)
            btn.setObjectName("res_filter_tab")
            btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            btn.clicked.connect(lambda checked, k=key: self._on_filter_tab(k))
            self._tab_group.addButton(btn)
            self._tabs[key] = btn
            lay.addWidget(btn)

        self._tabs["all"].setChecked(True)
        lay.addStretch()
        return w

    # ────────────────────────────────────────────────────────────
    #  EVENTS
    # ────────────────────────────────────────────────────────────

    def _on_filter_tab(self, key: str):
        self._active_filter = key
        self._apply_filters()

    def _on_add_expense(self):
        from ui.views.finances.expense_form_dialog import ExpenseFormDialog
        dlg = ExpenseFormDialog(parent=self)
        dlg.saved.connect(self._on_expense_saved)
        dlg.exec()

    def _on_expense_saved(self, data: dict):
        """Handle a newly saved (or edited) expense."""
        if data.get("id") and any(e["id"] == data["id"] for e in self._expenses):
            # Edit — update in-place
            for i, e in enumerate(self._expenses):
                if e["id"] == data["id"]:
                    self._expenses[i].update(data)
                    break
        else:
            # New — auto-assign local ID
            max_id = max((e["id"] for e in self._expenses), default=100)
            data["id"] = max_id + 1
            data["type"] = "expense"
            self._expenses.append(data)
        self._apply_filters()

    def _on_edit_expense(self, expense_id: int):
        expense = next((e for e in self._expenses if e["id"] == expense_id), None)
        if not expense:
            return
        from ui.views.finances.expense_form_dialog import ExpenseFormDialog
        dlg = ExpenseFormDialog(parent=self)
        dlg.set_data(expense)
        dlg.saved.connect(self._on_expense_saved)
        dlg.exec()

    def _on_delete_expense(self, expense_id: int):
        expense = next((e for e in self._expenses if e["id"] == expense_id), None)
        if not expense:
            return

        desc = expense.get("description", f"Expense #{expense_id}")
        if not confirm_delete(desc, "This action cannot be undone.", parent=self):
            return

        self._expenses.remove(expense)
        self._apply_filters()

    def _on_view_income(self, income_id: int):
        print(f"[FinancialView] view income: {income_id}")

    # ────────────────────────────────────────────────────────────
    #  FILTERING + TABLE REFRESH
    # ────────────────────────────────────────────────────────────

    def _apply_filters(self):
        """Rebuild table rows based on active filter + search text."""
        # Merge all transactions
        all_txns = []
        for item in self._income:
            all_txns.append(item)
        for item in self._expenses:
            all_txns.append(item)

        # Sort by date descending (dd-mm-yyyy → sortable)
        all_txns.sort(key=lambda t: self._parse_date_key(t.get("date", "")), reverse=True)

        # Filter by type
        if self._active_filter == "income":
            filtered = [t for t in all_txns if t["type"] == "income"]
        elif self._active_filter == "expense":
            filtered = [t for t in all_txns if t["type"] == "expense"]
        else:
            filtered = all_txns

        # Text search
        query = self._search_text.lower()
        if query:
            filtered = [
                t for t in filtered
                if query in t.get("description", "").lower()
                or query in t.get("category", "").lower()
                or query in t.get("reference", "").lower()
                or query in str(t.get("amount", ""))
            ]

        # Update stats
        total_income = sum(t["amount"] for t in self._income)
        total_expense = sum(t["amount"] for t in self._expenses)
        net = total_income - total_expense

        self._stats.set_value("total_income", total_income)
        self._stats.set_value("total_expense", total_expense)
        self._stats.set_value("net_balance", net)
        self._stats.set_value("transactions", len(all_txns))

        # Color net balance based on positive/negative
        chip = self._stats.get_chip("net_balance")
        if chip:
            chip.set_color("#28A745" if net >= 0 else "#DC3545")

        # Rebuild table
        self._table.clear_rows()

        if not filtered:
            if query:
                self._table.show_empty("search")
            else:
                self._table.show_empty("no_finances")
            return

        for txn in filtered:
            self._add_transaction_row(txn)

    @staticmethod
    def _parse_date_key(date_str: str) -> str:
        """Convert dd-mm-yyyy → yyyy-mm-dd for sorting."""
        parts = date_str.split("-")
        if len(parts) == 3:
            return f"{parts[2]}-{parts[1]}-{parts[0]}"
        return date_str

    def _add_transaction_row(self, txn: dict):
        """Add a single transaction row to the DataTable."""
        txn_id = txn["id"]
        txn_type = txn.get("type", "income")

        # Type badge
        badge = StatusBadge("paid" if txn_type == "income" else "unpaid")

        # Amount label with color
        amount_text = _format_amount(txn["amount"], txn_type)

        # Actions
        actions = QWidget()
        from PyQt6.QtWidgets import QHBoxLayout as HBox
        lay = HBox(actions)
        lay.setContentsMargins(4, 2, 4, 2)
        lay.setSpacing(6)
        lay.setAlignment(Qt.AlignmentFlag.AlignLeft)

        if txn_type == "income":
            v = IconBtn("fa5s.eye", "#2E75B6", "View")
            v.clicked.connect(lambda _tid=txn_id: self._on_view_income(_tid))
            lay.addWidget(v)
        else:
            e = IconBtn("fa5s.edit", "#F57C00", "Edit")
            d = IconBtn("fa5s.trash-alt", "#DC3545", "Delete")
            e.clicked.connect(lambda _tid=txn_id: self._on_edit_expense(_tid))
            d.clicked.connect(lambda _tid=txn_id: self._on_delete_expense(_tid))
            lay.addWidget(e)
            lay.addWidget(d)

        self._table.add_row([
            (txn.get("date", "—"), 2),
            (txn.get("description", "—"), 4),
            (txn.get("category", "—"), 2),
            (amount_text, 2),
            (txn.get("method", "—"), 2),
            (badge, 2),
            (actions, 2),
        ])

    # ────────────────────────────────────────────────────────────
    #  PUBLIC API (called by TopBar search via MainWindow)
    # ────────────────────────────────────────────────────────────

    def filter_by_text(self, text: str):
        """Called by MainWindow when TopBar search changes."""
        self._search_text = text.strip()
        self._apply_filters()

    def refresh(self):
        """Reload data from backend. TODO: wire to API."""
        self._apply_filters()