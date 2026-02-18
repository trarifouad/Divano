"""
Dashboard View
Main landing page — overview of today's activity.
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFrame, QPushButton, QSizePolicy
)
from PyQt6.QtCore import Qt


class DashboardView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("view_content")
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(20)

        # ── Row 1: Stat cards ──────────────────────────────────────
        cards_row = QHBoxLayout()
        cards_row.setSpacing(16)
        for label in ["📦  Today's Pickups", "↩  Today's Returns",
                      "⚠  Late Returns", "🧼  In Cleaning"]:
            cards_row.addWidget(self._stat_card(label))
        root.addLayout(cards_row)

        # ── Row 2: Quick actions ───────────────────────────────────
        actions_frame = self._section_frame("Quick Actions")
        actions_row = QHBoxLayout()
        actions_row.setSpacing(12)
        for text in ["＋  New Reservation", "＋  New Client", "✔  Check In / Out"]:
            btn = QPushButton(text)
            btn.setObjectName("quick_action_btn")
            btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            btn.setFixedHeight(48)
            actions_row.addWidget(btn)
        actions_row.addStretch()
        actions_frame.layout().addLayout(actions_row)
        root.addWidget(actions_frame)

        # ── Row 3: Recent activity + Notifications ─────────────────
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(16)

        activity = self._section_frame("Recent Activity")
        activity.layout().addWidget(self._placeholder_label("Last 10 reservations / payments table"))
        bottom_row.addWidget(activity, stretch=3)

        notifications = self._section_frame("🔔  Notifications")
        notifications.layout().addWidget(self._placeholder_label("Top 5 alerts\n(Critical · Important · Info)"))
        bottom_row.addWidget(notifications, stretch=2)

        root.addLayout(bottom_row, stretch=1)

    # ── helpers ────────────────────────────────────────────────────

    def _stat_card(self, label: str) -> QFrame:
        card = QFrame()
        card.setObjectName("stat_card")
        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        card.setFixedHeight(110)
        layout = QVBoxLayout(card)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        number = QLabel("—")
        number.setObjectName("stat_number")
        number.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(number)

        lbl = QLabel(label)
        lbl.setObjectName("stat_label")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(lbl)

        return card

    def _section_frame(self, title: str) -> QFrame:
        frame = QFrame()
        frame.setObjectName("section_frame")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(10)

        header = QLabel(title)
        header.setObjectName("section_title")
        layout.addWidget(header)

        return frame

    def _placeholder_label(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setObjectName("placeholder_label")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        return lbl