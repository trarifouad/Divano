"""
Client List View
Browse, search, and manage all clients.
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFrame, QPushButton, QSizePolicy
)
from PyQt6.QtCore import Qt


class ClientListView(QWidget):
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

        add_btn = QPushButton("＋  Add Client")
        add_btn.setObjectName("primary_btn")
        add_btn.setFixedHeight(40)
        toolbar.addWidget(add_btn)

        root.addLayout(toolbar)

        # ── Stat strip ─────────────────────────────────────────────
        stats = QHBoxLayout()
        stats.setSpacing(12)
        for label in ["Total Clients: —", "Active: —", "New This Month: —"]:
            chip = QLabel(label)
            chip.setObjectName("stat_chip")
            stats.addWidget(chip)
        stats.addStretch()
        root.addLayout(stats)

        # ── Filter bar ─────────────────────────────────────────────
        filter_bar = QHBoxLayout()
        filter_bar.setSpacing(8)
        for text in ["All", "Active", "Inactive"]:
            btn = QPushButton(text)
            btn.setObjectName("filter_tab_btn")
            btn.setFixedHeight(34)
            btn.setCheckable(True)
            filter_bar.addWidget(btn)
        filter_bar.addStretch()
        root.addLayout(filter_bar)

        # ── Clients table ──────────────────────────────────────────
        table_frame = QFrame()
        table_frame.setObjectName("table_frame")
        table_layout = QVBoxLayout(table_frame)
        table_layout.setContentsMargins(0, 0, 0, 0)

        # Table header
        header = self._table_row(
            ["ID", "Name", "Phone", "Email", "Total Rentals", "Last Rental", "Status", "Actions"],
            is_header=True
        )
        table_layout.addWidget(header)

        # Placeholder rows
        for i in range(6):
            row = self._table_row(
                ["—", "Client Name", "+213 — — — — —", "email@example.com",
                 "—", "—", "Active", "View · Edit · Delete"]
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
        """Called by MainWindow when TopBar search changes."""
        # TODO: filter table
        print(f"[ClientListView] filter: {text!r}")