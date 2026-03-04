"""
status_badge.py
---------------
Reusable colored status badge widget.
Used in inventory tables to show piece/series availability status.

Usage:
    badge = StatusBadge("Available")
    badge = StatusBadge("Rented")
    badge = StatusBadge("Cleaning")

    # In a table cell:
    table.setCellWidget(row, col, StatusBadge(status_text))
"""

from PyQt6.QtWidgets import QLabel, QWidget, QHBoxLayout, QSizePolicy
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPainter, QColor, QPainterPath


# ── Status config: (background, text color, dot color, display label) ──
STATUS_CONFIG = {
    "available":   ("#E8F5E9", "#1B5E20", "#28A745", "Available"),
    "reserved":    ("#FFF3E0", "#7f4f00", "#F57C00", "Reserved"),
    "rented":      ("#FFEBEE", "#B71C1C", "#DC3545", "Rented"),
    "cleaning":    ("#F3E5F5", "#4A148C", "#9C27B0", "Cleaning"),
    "damaged":     ("#ECEFF1", "#37474F", "#546E7A", "Damaged"),
    "lost":        ("#E3F2FD", "#0D47A1", "#1565C0", "Lost"),
    "maintenance": ("#FFF8E1", "#4E342E", "#795548", "Maintenance"),
    "new":         ("#E8F5E9", "#1B5E20", "#28A745", "New"),
    "good":        ("#E3F2FD", "#0D47A1", "#2196F3", "Good"),
    "fair":        ("#FFF3E0", "#7f4f00", "#FF9800", "Fair"),
    "active":      ("#E8F5E9", "#1B5E20", "#28A745", "Active"),
    "pending":     ("#FFFBEB", "#D97706", "#D97706", "Pending"),
    "completed":   ("#F0FDF4", "#15803D", "#15803D", "Completed"),
    "cancelled":   ("#FFF5F5", "#DC3545", "#DC3545", "Cancelled"),
    "paid":        ("#F0FDF4", "#15803D", "#15803D", "Paid"),
    "partial":     ("#FFFBEB", "#D97706", "#D97706", "Partial"),
    "unpaid":      ("#FFF5F5", "#DC3545", "#DC3545", "Unpaid"),
    "inactive":    ("#ECEFF1", "#37474F", "#546E7A", "Inactive"),
    "low stock":   ("#FFF3E0", "#7f4f00", "#F57C00", "Low Stock"),
    "all rented":  ("#FFEBEE", "#B71C1C", "#DC3545", "All Rented"),
    "income":      ("#ECFDF5", "#065F46", "#059669", "Income"),
    "expense":     ("#FEF2F2", "#991B1B", "#DC2626", "Expense"),
    # ── Reservation workflow statuses ─────────────────────────────────────
    "unconfirmed": ("#FFF7ED", "#9A3412", "#EA580C", "Unconfirmed"),  # orange  — deposit < 2000 DZD
    "confirmed":   ("#EFF6FF", "#1E40AF", "#3B82F6", "Confirmed"),    # blue    — deposit ≥ 2000 DZD
    "picked up":   ("#F5F3FF", "#5B21B6", "#7C3AED", "Picked Up"),    # purple  — costume with client
    "late":        ("#FEF2F2", "#991B1B", "#EF4444", "Late"),          # red     — overdue return
}


class StatusBadge(QWidget):
    """
    Colored pill-shaped badge with dot + label.
    Background is drawn via paintEvent to work correctly in PyQt6.
    """

    def __init__(self, status: str, parent=None):
        super().__init__(parent)
        self._status = status.lower().strip()

        cfg = STATUS_CONFIG.get(
            self._status,
            ("#ECEFF1", "#37474F", "#546E7A", self._status.title())
        )
        self._bg_color   = QColor(cfg[0])
        self._text_color = cfg[1]
        self._dot_color  = cfg[2]
        self._label_text = cfg[3]

        self._build_ui()

    def _build_ui(self):
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, False)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 0, 12, 0)
        layout.setSpacing(6)

        dot = QLabel("●")
        dot.setFont(QFont("Poppins", 9))
        dot.setStyleSheet(f"color: {self._dot_color}; background: transparent;")
        dot.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

        text = QLabel(self._label_text)
        text.setFont(QFont("Poppins", 10))
        text.setStyleSheet(f"color: {self._text_color}; background: transparent;")
        text.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

        layout.addWidget(dot)
        layout.addWidget(text)

        self.setFixedHeight(26)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.adjustSize()

    def paintEvent(self, event):
        """Draw pill-shaped background using QPainter (bypasses stylesheet issues)."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        path = QPainterPath()
        rect = self.rect().adjusted(0, 1, 0, -1)
        path.addRoundedRect(
            float(rect.x()), float(rect.y()),
            float(rect.width()), float(rect.height()),
            12.0, 12.0
        )

        # Background fill
        painter.fillPath(path, self._bg_color)

        # Subtle border
        border_color = QColor(self._dot_color)
        border_color.setAlpha(60)
        painter.setPen(border_color)
        painter.drawPath(path)

        painter.end()

    def set_status(self, status: str):
        """Update the badge status dynamically."""
        # Clear layout
        while self.layout().count():
            item = self.layout().takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self._status = status.lower().strip()
        cfg = STATUS_CONFIG.get(
            self._status,
            ("#ECEFF1", "#37474F", "#546E7A", self._status.title())
        )
        self._bg_color   = QColor(cfg[0])
        self._text_color = cfg[1]
        self._dot_color  = cfg[2]
        self._label_text = cfg[3]
        self._build_ui()
        self.update()


class ConditionBadge(StatusBadge):
    """Convenience subclass for piece condition (New/Good/Fair/Damaged)."""
    _MAP = {"new": "new", "good": "good", "fair": "fair", "damaged": "damaged"}

    def __init__(self, condition: str, parent=None):
        super().__init__(self._MAP.get(condition.lower(), "fair"), parent)


class LateBadge(StatusBadge):
    """
    Compact red 'LATE · Xd' pill.
    Shown in the End Date column when status == picked_up AND end_date < today.

    Usage:
        badge = LateBadge(days_late=3)   # renders "LATE · 3d"
    """

    def __init__(self, days_late: int, parent=None):
        super().__init__("late", parent)
        # Override the label text injected by _build_ui
        for i in range(self.layout().count()):
            widget = self.layout().itemAt(i).widget()
            if isinstance(widget, QLabel) and widget.text() not in ("●",):
                widget.setText(f"LATE · {days_late}d")
                self.adjustSize()
                break


# ── Quick demo ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication, QVBoxLayout, QHBoxLayout, QLabel

    app = QApplication(sys.argv)

    window = QWidget()
    window.setWindowTitle("StatusBadge — Demo")
    window.setStyleSheet("background: #F8F9FA;")

    main = QVBoxLayout(window)
    main.setContentsMargins(30, 30, 30, 30)
    main.setSpacing(16)

    title = QLabel("Status Badges")
    title.setFont(QFont("Poppins", 14, QFont.Weight.Bold))
    title.setStyleSheet("color: #212529;")
    main.addWidget(title)

    statuses = [
        ["available", "reserved", "rented", "cleaning"],
        ["damaged",   "lost",     "maintenance", "new"],
        ["good",      "fair",     "active",   "inactive"],
        ["low stock", "all rented"],
    ]

    for row_statuses in statuses:
        row = QHBoxLayout()
        row.setSpacing(12)
        for s in row_statuses:
            row.addWidget(StatusBadge(s))
        row.addStretch()
        main.addLayout(row)

    main.addStretch()
    window.resize(580, 280)
    window.show()
    sys.exit(app.exec())