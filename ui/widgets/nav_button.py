"""
nav_button.py
-------------
Custom navigation button with icon and hover effects.

Animation note: QPropertyAnimation on `b"geometry"` is unreliable for
widgets managed by a QLayout — the layout recalculates geometry on every
repaint and snaps the widget back. Hover highlighting is handled entirely
by QSS (see style.qss NavButton:hover rules). Only the QtAwesome icon color
needs Python-side handling on hover, since QSS cannot recolor rasterized
pixmaps.
"""

from PyQt6.QtWidgets import QPushButton, QHBoxLayout, QLabel
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap

try:
    import qtawesome as qta
    QTAWESOME_AVAILABLE = True
except ImportError:
    QTAWESOME_AVAILABLE = False


class NavButton(QPushButton):
    """
    Navigation button with QtAwesome icon and label.

    Icon color changes are handled in Python (enterEvent / leaveEvent /
    setChecked), because QSS cannot recolor pre-rendered QtAwesome pixmaps.
    Background / border hover effects are handled by QSS.
    """

    # Icon colors
    COLOR_ACTIVE  = "#243350"   # checked state
    COLOR_HOVER   = "#212529"   # mouse-over (unchecked)
    COLOR_DEFAULT = "#9F9F9F"   # normal unchecked

    def __init__(self, text: str, icon_name: str | None = None, parent=None):
        super().__init__(parent)

        self.icon_name = icon_name
        self._use_qtawesome = (
            QTAWESOME_AVAILABLE
            and bool(icon_name)
            and not (icon_name or "").endswith(".svg")
        )

        # ── Layout ──────────────────────────────────────────────
        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 0, 15, 0)
        layout.setSpacing(8)
        layout.setAlignment(Qt.AlignmentFlag.AlignLeft)

        # Icon label
        self.icon_label = QLabel()
        self.icon_label.setObjectName("nav_icon")
        self.icon_label.setFixedSize(24, 24)
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        if icon_name:
            self._render_icon(self.COLOR_DEFAULT)

        # Text label
        self.text_label = QLabel(text)
        self.text_label.setObjectName("nav_text")

        layout.addWidget(self.icon_label)
        layout.addWidget(self.text_label)
        layout.addStretch()

        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(50)

    # ── Icon rendering ─────────────────────────────────────────

    def _render_icon(self, color: str):
        """Re-render the QtAwesome icon with the given color."""
        if not self.icon_name:
            return

        if self._use_qtawesome:
            try:
                pixmap = qta.icon(self.icon_name, color=color).pixmap(24, 24)
                self.icon_label.setPixmap(pixmap)
                return
            except Exception:
                pass  # fall through to text fallback

        # Text fallback (emoji / first char)
        self.icon_label.setText(self.icon_name)
        font = self.icon_label.font()
        font.setPointSize(16)
        self.icon_label.setFont(font)

    # ── State changes ──────────────────────────────────────────

    def setChecked(self, checked: bool):
        """Override to sync icon color with checked state."""
        super().setChecked(checked)
        self._render_icon(self.COLOR_ACTIVE if checked else self.COLOR_DEFAULT)

    def enterEvent(self, event):
        """Highlight icon on hover (only when not already active)."""
        super().enterEvent(event)
        if not self.isChecked():
            self._render_icon(self.COLOR_HOVER)

    def leaveEvent(self, event):
        """Restore icon color when mouse leaves."""
        super().leaveEvent(event)
        if not self.isChecked():
            self._render_icon(self.COLOR_DEFAULT)