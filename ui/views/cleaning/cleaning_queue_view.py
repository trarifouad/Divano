"""
Cleaning Queue View
Track pieces currently being cleaned or awaiting cleaning.
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFrame, QPushButton, QSizePolicy
)
from PyQt6.QtCore import Qt


class CleaningQueueView(QWidget):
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
        root.addLayout(toolbar)

        # ── Stat strip ─────────────────────────────────────────────
        stats = QHBoxLayout()
        stats.setSpacing(12)
        for label in ["In Cleaning: —", "Ready Soon: —",
                      "Avg Duration: — hrs", "Completed Today: —"]:
            chip = QLabel(label)
            chip.setObjectName("stat_chip")
            stats.addWidget(chip)
        stats.addStretch()
        root.addLayout(stats)

        # ── Active cleaning table ──────────────────────────────────
        active_label = QLabel("🧼  Active — In Progress")
        active_label.setObjectName("section_title")
        root.addWidget(active_label)

        active_frame = QFrame()
        active_frame.setObjectName("table_frame")
        active_layout = QVBoxLayout(active_frame)
        active_layout.setContentsMargins(0, 0, 0, 0)
        active_layout.setSpacing(0)

        active_header = self._table_row(
            ["Piece ID", "Series", "Started At", "Expected Ready", "Time Remaining", "Actions"],
            is_header=True
        )
        active_layout.addWidget(active_header)

        for _ in range(4):
            row = self._table_row(
                ["s1v46", "Classic Navy Blue", "—/— —:—", "—/— —:—", "— hrs —  min",
                 "✔ Mark Ready · ＋ Extend · ✖ Damaged"]
            )
            active_layout.addWidget(row)

        root.addWidget(active_frame)

        # ── Completed today ────────────────────────────────────────
        done_label = QLabel("✅  Completed Today")
        done_label.setObjectName("section_title")
        root.addWidget(done_label)

        done_frame = QFrame()
        done_frame.setObjectName("table_frame")
        done_layout = QVBoxLayout(done_frame)
        done_layout.setContentsMargins(0, 0, 0, 0)
        done_layout.setSpacing(0)

        done_header = self._table_row(
            ["Piece ID", "Series", "Started At", "Completed At", "Duration", "Status"],
            is_header=True
        )
        done_layout.addWidget(done_header)

        for _ in range(3):
            row = self._table_row(
                ["s1p46", "Classic Navy Blue", "—/— —:—", "—/— —:—", "— hrs", "Available"]
            )
            done_layout.addWidget(row)

        root.addWidget(done_frame, stretch=1)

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
        print(f"[CleaningQueueView] filter: {text!r}")