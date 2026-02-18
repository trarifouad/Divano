"""
Reports Dashboard View
Business analytics and export center.
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFrame, QPushButton, QSizePolicy
)
from PyQt6.QtCore import Qt


class ReportsDashboard(QWidget):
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

        for text in ["⬇  Export PDF", "⬇  Export Excel"]:
            btn = QPushButton(text)
            btn.setObjectName("secondary_btn")
            btn.setFixedHeight(40)
            toolbar.addWidget(btn)

        root.addLayout(toolbar)

        # ── Report type tabs ───────────────────────────────────────
        tabs = QHBoxLayout()
        tabs.setSpacing(0)
        for text in ["Revenue", "Inventory", "Clients", "Custom"]:
            btn = QPushButton(text)
            btn.setObjectName("tab_btn")
            btn.setFixedHeight(38)
            btn.setCheckable(True)
            tabs.addWidget(btn)
        tabs.addStretch()

        # Date range picker
        date_label = QLabel("Period:")
        date_label.setObjectName("filter_label")
        tabs.addWidget(date_label)

        for text in ["Today", "This Week", "This Month", "Custom Range"]:
            btn = QPushButton(text)
            btn.setObjectName("filter_tab_btn")
            btn.setFixedHeight(34)
            btn.setCheckable(True)
            tabs.addWidget(btn)

        root.addLayout(tabs)

        # ── KPI Cards ──────────────────────────────────────────────
        cards_row = QHBoxLayout()
        cards_row.setSpacing(16)
        for label, sub in [
            ("Total Revenue", "0 DZD"),
            ("Total Reservations", "—"),
            ("Active Clients", "—"),
            ("Avg Rental Value", "0 DZD"),
        ]:
            cards_row.addWidget(self._kpi_card(label, sub))
        root.addLayout(cards_row)

        # ── Charts area ────────────────────────────────────────────
        charts_row = QHBoxLayout()
        charts_row.setSpacing(16)

        charts_row.addWidget(
            self._chart_placeholder("Revenue Trend", "Line chart — Daily / Weekly / Monthly"),
            stretch=3
        )
        charts_row.addWidget(
            self._chart_placeholder("By Category", "Bar chart — Revenue per series type"),
            stretch=2
        )
        charts_row.addWidget(
            self._chart_placeholder("Payment Methods", "Pie chart — Cash / BaridiMob / CCP…"),
            stretch=2
        )
        root.addLayout(charts_row, stretch=1)

        # ── Summary table ──────────────────────────────────────────
        summary_label = QLabel("Detailed Breakdown")
        summary_label.setObjectName("section_title")
        root.addWidget(summary_label)

        table_frame = QFrame()
        table_frame.setObjectName("table_frame")
        table_layout = QVBoxLayout(table_frame)
        table_layout.setContentsMargins(0, 0, 0, 0)
        table_layout.setSpacing(0)

        header = self._table_row(
            ["Period", "Reservations", "Revenue", "Avg Value", "Top Client", "Top Series"],
            is_header=True
        )
        table_layout.addWidget(header)

        for _ in range(4):
            row = self._table_row(["—", "—", "— DZD", "— DZD", "—", "—"])
            table_layout.addWidget(row)

        root.addWidget(table_frame)

    # ── helpers ────────────────────────────────────────────────────

    def _kpi_card(self, label: str, sub: str) -> QFrame:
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

    def _chart_placeholder(self, title: str, description: str) -> QFrame:
        frame = QFrame()
        frame.setObjectName("chart_placeholder")
        frame.setMinimumHeight(200)
        layout = QVBoxLayout(frame)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        lbl = QLabel(title)
        lbl.setObjectName("section_title")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(lbl)

        desc = QLabel(description)
        desc.setObjectName("placeholder_label")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(desc)

        return frame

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
        print(f"[ReportsDashboard] filter: {text!r}")