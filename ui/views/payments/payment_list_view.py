"""
Payment List View
Browse and record all payments and refunds.
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFrame, QPushButton, QSizePolicy
)
from PyQt6.QtCore import Qt


class PaymentListView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("view_content")
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(16)

        # ── Toolbar ────────────────────────────────────────────────
        toolbar = QHBoxLayout()
        toolbar.addStretch()

        export_btn = QPushButton("⬇  Export")
        export_btn.setObjectName("secondary_btn")
        export_btn.setFixedHeight(40)
        toolbar.addWidget(export_btn)

        record_btn = QPushButton("＋  Record Payment")
        record_btn.setObjectName("primary_btn")
        record_btn.setFixedHeight(40)
        toolbar.addWidget(record_btn)

        root.addLayout(toolbar)

        # ── Summary cards ──────────────────────────────────────────
        cards_row = QHBoxLayout()
        cards_row.setSpacing(16)
        for label, sub in [
            ("Collected Today", "0 DZD"),
            ("Pending Payments", "— reservations"),
            ("Overdue Payments", "— clients"),
            ("Total This Month", "0 DZD"),
        ]:
            cards_row.addWidget(self._summary_card(label, sub))
        root.addLayout(cards_row)

        # ── Filter tabs ────────────────────────────────────────────
        tabs = QHBoxLayout()
        tabs.setSpacing(0)
        for text in ["All", "Paid", "Partial", "Unpaid", "Refunds"]:
            btn = QPushButton(text)
            btn.setObjectName("tab_btn")
            btn.setFixedHeight(38)
            btn.setCheckable(True)
            tabs.addWidget(btn)
        tabs.addStretch()

        # Payment method filters
        for text in ["Cash", "BaridiMob", "CCP", "Dahabia", "Check"]:
            btn = QPushButton(text)
            btn.setObjectName("filter_tab_btn")
            btn.setFixedHeight(34)
            btn.setCheckable(True)
            tabs.addWidget(btn)

        root.addLayout(tabs)

        # ── Table ──────────────────────────────────────────────────
        table_frame = QFrame()
        table_frame.setObjectName("table_frame")
        table_layout = QVBoxLayout(table_frame)
        table_layout.setContentsMargins(0, 0, 0, 0)
        table_layout.setSpacing(0)

        header = self._table_row(
            ["Date", "Reservation", "Client", "Amount", "Method", "Status", "Actions"],
            is_header=True
        )
        table_layout.addWidget(header)

        for _ in range(7):
            row = self._table_row(
                ["—/—/—", "#—", "Client Name", "— DZD", "Cash", "Paid", "View Receipt · Refund"]
            )
            table_layout.addWidget(row)

        table_layout.addStretch()
        root.addWidget(table_frame, stretch=1)

        # ── Pagination ─────────────────────────────────────────────
        pagination = QHBoxLayout()
        pagination.addStretch()
        for text in ["‹ Prev", "1", "2", "3", "Next ›"]:
            btn = QPushButton(text)
            btn.setObjectName("pagination_btn")
            btn.setFixedSize(48, 32)
            pagination.addWidget(btn)
        root.addLayout(pagination)

    # ── helpers ────────────────────────────────────────────────────

    def _summary_card(self, label: str, sub: str) -> QFrame:
        card = QFrame()
        card.setObjectName("stat_card")
        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        card.setFixedHeight(90)
        layout = QVBoxLayout(card)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        lbl = QLabel(label)
        lbl.setObjectName("stat_label")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(lbl)

        val = QLabel(sub)
        val.setObjectName("stat_number")
        val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(val)

        return card

    def _table_row(self, columns: list, is_header=False) -> QFrame:
        row = QFrame()
        row.setObjectName("table_header_row" if is_header else "table_row")
        row.setFixedHeight(44)
        layout = QHBoxLayout(row)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(0)
        for col in columns:
            lbl = QLabel(col)
            lbl.setObjectName("table_header_cell" if is_header else "table_cell")
            lbl.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
            layout.addWidget(lbl)
        return row

    def filter_by_text(self, text: str):
        print(f"[PaymentListView] filter: {text!r}")