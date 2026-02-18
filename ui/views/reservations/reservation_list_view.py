"""
Reservation List View
Browse and manage all reservations.
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFrame, QPushButton, QSizePolicy
)
from PyQt6.QtCore import Qt


class ReservationListView(QWidget):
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

        calendar_btn = QPushButton("📅  Availability Calendar")
        calendar_btn.setObjectName("secondary_btn")
        calendar_btn.setFixedHeight(40)
        toolbar.addWidget(calendar_btn)

        new_btn = QPushButton("＋  New Reservation")
        new_btn.setObjectName("primary_btn")
        new_btn.setFixedHeight(40)
        toolbar.addWidget(new_btn)

        root.addLayout(toolbar)

        # ── Status tabs ────────────────────────────────────────────
        tabs = QHBoxLayout()
        tabs.setSpacing(0)
        for text in ["All", "Pending", "Active", "Completed", "Cancelled"]:
            btn = QPushButton(text)
            btn.setObjectName("tab_btn")
            btn.setFixedHeight(38)
            btn.setCheckable(True)
            tabs.addWidget(btn)
        tabs.addStretch()
        root.addLayout(tabs)

        # ── Stat strip ─────────────────────────────────────────────
        stats = QHBoxLayout()
        stats.setSpacing(12)
        for label in ["Total: —", "Active: —", "Pending: —",
                      "Today's Pickups: —", "Today's Returns: —", "Late: —"]:
            chip = QLabel(label)
            chip.setObjectName("stat_chip")
            stats.addWidget(chip)
        stats.addStretch()
        root.addLayout(stats)

        # ── Table ──────────────────────────────────────────────────
        table_frame = QFrame()
        table_frame.setObjectName("table_frame")
        table_layout = QVBoxLayout(table_frame)
        table_layout.setContentsMargins(0, 0, 0, 0)
        table_layout.setSpacing(0)

        header = self._table_row(
            ["ID", "Client", "Pieces", "Start Date", "End Date",
             "Status", "Payment", "Actions"],
            is_header=True
        )
        table_layout.addWidget(header)

        for _ in range(7):
            row = self._table_row(
                ["#—", "Client Name", "s1v46, s1p46", "—/—/—", "—/—/—",
                 "Active", "Partial", "View · Check In · Extend · Cancel"]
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
        print(f"[ReservationListView] filter: {text!r}")