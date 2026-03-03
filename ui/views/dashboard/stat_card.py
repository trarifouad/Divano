"""
stat_card.py
------------
Reusable stat card widget for the Dashboard.

Each card shows:
  - A large number (value)
  - A label below it
  - A colored left‑border accent strip
  - An optional icon (via qtawesome)

Usage:
    card = StatCard("Pickups Today", "#1F4788", "fa5s.arrow-up")
    card.set_value(12)
"""

from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QSizePolicy,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

try:
    import qtawesome as qta
    _QTA = True
except ImportError:
    _QTA = False


class StatCard(QFrame):
    """
    Dashboard KPI card with accent colour, icon, big number & label.

    Layout:
        ┌───┬────────────────────┐
        │ ▌ │  [icon]            │
        │ ▌ │  42                │
        │ ▌ │  Pickups Today     │
        └───┴────────────────────┘
    """

    def __init__(
        self,
        title: str,
        color: str = "#1C2C55",
        icon_name: str = "",
        parent=None,
    ):
        super().__init__(parent)
        self.setObjectName("dash_stat_card")
        self._color = color

        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setFixedHeight(120)

        # Outer layout
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 16)
        root.setSpacing(4)

        # Icon row
        if icon_name and _QTA:
            icon_lbl = QLabel()
            icon_lbl.setPixmap(qta.icon(icon_name, color=color).pixmap(22, 22))
            icon_lbl.setFixedSize(28, 28)
            icon_lbl.setObjectName("dash_stat_icon")
            root.addWidget(icon_lbl)
        else:
            root.addSpacing(6)

        # Big number
        self._value_lbl = QLabel("—")
        self._value_lbl.setObjectName("dash_stat_value")
        self._value_lbl.setFont(QFont("Segoe UI", 26, QFont.Weight.ExtraBold))
        self._value_lbl.setStyleSheet(f"color: {color}; background: transparent;")
        root.addWidget(self._value_lbl)

        # Label
        self._title_lbl = QLabel(title)
        self._title_lbl.setObjectName("dash_stat_title")
        root.addWidget(self._title_lbl)

    # ── Public API ─────────────────────────────────────────────

    def set_value(self, n: int | str):
        """Update the big number displayed."""
        self._value_lbl.setText(str(n))

    def value_text(self) -> str:
        return self._value_lbl.text()
