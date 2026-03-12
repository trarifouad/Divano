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
    QButtonGroup, QPushButton, QFrame, QSizePolicy,
    QGraphicsDropShadowEffect,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCursor, QFont, QColor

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
    formatted = f"{amount:,.0f} DA"
    if txn_type == "income":
        return f"+{formatted}"
    elif txn_type == "expense":
        return f"-{formatted}"
    return formatted


def _format_dz(value: float) -> str:
    """Format a monetary value with DZD suffix."""
    return f"{value:,.0f} DA"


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
        root.addSpacing(24)

        # ── Stats cards ────────────────────────────────────────
        root.addWidget(self._build_finance_cards())
        root.addSpacing(24)

        # ── Table section title + filter tabs row ──────────────
        root.addWidget(self._build_table_toolbar())
        root.addSpacing(16)

        # ── Transactions table ─────────────────────────────────
        self._table = DataTable()
        self._table.set_header([
            ("Date", 2),
            ("Description", 4),
            ("Category", 2),
            ("Amount", 2),
            ("Method", 2),
            ("Type", 1),
            ("Actions", 1),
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

    # ── Finance Summary Cards ──

    def _build_finance_cards(self) -> QWidget:
        """Build prominent financial summary cards with icons and colored accents."""
        container = QWidget()
        row = QHBoxLayout(container)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(16)

        self._card_widgets: dict[str, dict] = {}

        cards_config = [
            ("total_income",  "Total Income",    "#059669", "#ECFDF5", "fa5s.arrow-down"),
            ("total_expense", "Total Expenses",  "#DC2626", "#FEF2F2", "fa5s.arrow-up"),
            ("net_balance",   "Net Balance",     "#1C2C55", "#EEF2FF", "fa5s.wallet"),
            ("transactions",  "Transactions",    "#6366F1", "#EEF2FF", "fa5s.exchange-alt"),
        ]

        for key, label, color, bg_color, icon_name in cards_config:
            card = self._create_summary_card(key, label, color, bg_color, icon_name)
            row.addWidget(card, 1)

        return container

    def _create_summary_card(
        self, key: str, label: str, color: str, bg_color: str, icon_name: str
    ) -> QFrame:
        """Create a single financial summary card."""
        card = QFrame()
        card.setObjectName("fin_summary_card")
        card.setFixedHeight(100)
        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        card.setStyleSheet(f"""
            QFrame#fin_summary_card {{
                background: #FFFFFF;
                border: 1px solid #EAEDF1;
                border-radius: 14px;
                border-left: 4px solid {color};
            }}
            QFrame#fin_summary_card:hover {{
                border-color: #CBD5E1;
                border-left: 4px solid {color};
            }}
        """)

        # Drop shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(16)
        shadow.setOffset(0, 2)
        shadow.setColor(QColor(0, 0, 0, 18))
        card.setGraphicsEffect(shadow)

        lay = QHBoxLayout(card)
        lay.setContentsMargins(18, 16, 18, 16)
        lay.setSpacing(14)

        # Icon circle
        icon_wrap = QFrame()
        icon_wrap.setFixedSize(44, 44)
        icon_wrap.setStyleSheet(f"""
            background: {bg_color};
            border-radius: 22px;
            border: none;
        """)
        icon_lay = QHBoxLayout(icon_wrap)
        icon_lay.setContentsMargins(0, 0, 0, 0)
        try:
            import qtawesome as qta
            icon_lbl = QLabel()
            icon_lbl.setPixmap(qta.icon(icon_name, color=color).pixmap(20, 20))
            icon_lbl.setStyleSheet("background: transparent; border: none;")
            icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            icon_lay.addWidget(icon_lbl)
        except ImportError:
            pass
        lay.addWidget(icon_wrap)

        # Text column
        text_col = QVBoxLayout()
        text_col.setContentsMargins(0, 0, 0, 0)
        text_col.setSpacing(4)

        title_lbl = QLabel(label)
        title_lbl.setFont(QFont("Poppins", 10, QFont.Weight.Medium))
        title_lbl.setStyleSheet("color: #9CA3AF; background: transparent; border: none;")
        text_col.addWidget(title_lbl)

        value_lbl = QLabel("0 DA")
        value_lbl.setFont(QFont("Poppins", 20, QFont.Weight.ExtraBold))
        value_lbl.setStyleSheet(f"color: {color}; background: transparent; border: none;")
        text_col.addWidget(value_lbl)

        lay.addLayout(text_col, 1)

        self._card_widgets[key] = {
            "card": card,
            "value_lbl": value_lbl,
            "color": color,
        }
        return card

    # ── Table toolbar (section title + filter tabs) ──

    def _build_table_toolbar(self) -> QWidget:
        w = QWidget()
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        # Filter tabs (left-aligned, like other views)
        self._tab_group = QButtonGroup(self)
        self._tab_group.setExclusive(True)
        self._tabs: dict[str, QPushButton] = {}

        for key, label, icon_name in [
            ("all",     "All",       "fa5s.list"),
            ("income",  "Income",    "fa5s.arrow-down"),
            ("expense", "Expenses",  "fa5s.arrow-up"),
        ]:
            btn = QPushButton()
            btn.setCheckable(True)
            btn.setObjectName("res_filter_tab")
            btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            btn.setFixedHeight(34)

            # Set icon + text
            try:
                import qtawesome as qta
                color_map = {"all": "#64748B", "income": "#059669", "expense": "#DC2626"}
                btn.setIcon(qta.icon(icon_name, color=color_map.get(key, "#64748B")))
            except ImportError:
                pass
            btn.setText(f"  {label}  ")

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

        # Update summary cards
        total_income = sum(t["amount"] for t in self._income)
        total_expense = sum(t["amount"] for t in self._expenses)
        net = total_income - total_expense

        self._update_card("total_income",  total_income)
        self._update_card("total_expense", total_expense)
        self._update_card("net_balance",   net, positive_color="#059669", negative_color="#DC2626")
        self._update_card("transactions",  len(all_txns), is_count=True)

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

    def _update_card(self, key: str, value, positive_color: str = "",
                     negative_color: str = "", is_count: bool = False):
        """Update a summary card's displayed value."""
        info = self._card_widgets.get(key)
        if not info:
            return
        lbl = info["value_lbl"]
        if is_count:
            lbl.setText(str(value))
        else:
            lbl.setText(_format_dz(abs(value) if isinstance(value, (int, float)) else value))

        # Dynamic color for net balance
        if positive_color and negative_color:
            color = positive_color if value >= 0 else negative_color
            lbl.setStyleSheet(f"color: {color}; background: transparent; border: none;")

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

        # Type badge — use "income" / "expense" labels
        badge = StatusBadge("income" if txn_type == "income" else "expense")

        # Amount label with color
        amount_text = _format_amount(txn["amount"], txn_type)
        amount_widget = QLabel(amount_text)
        amount_widget.setAlignment(Qt.AlignmentFlag.AlignCenter)
        amount_widget.setFont(QFont("Poppins", 12, QFont.Weight.Bold))
        if txn_type == "income":
            amount_widget.setStyleSheet(
                "color: #059669; background: transparent;"
            )
        else:
            amount_widget.setStyleSheet(
                "color: #DC2626; background: transparent;"
            )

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
            (amount_widget, 2),
            (txn.get("method", "—"), 2),
            (badge, 1),
            (actions, 1),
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
