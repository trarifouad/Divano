"""
data_table.py
-------------
Reusable data table components for displaying tabular data consistently across all views.

Fixes vs previous version:
- AvailabilityBadge: no longer stretches full column width (Fixed pill + Expanding container)
- Colors: use QColor(r,g,b,alpha) instead of 8-digit hex (Qt QSS does not support #RRGGBBAA)
- AvailabilityBadge: custom paintEvent with progress fill for visual clarity
- StatChip: card-style with bold count, colored left accent, readable label
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QScrollArea, QSizePolicy,
)
from PyQt6.QtCore import Qt, QRect, QRectF
from PyQt6.QtGui import QFont, QPainter, QColor, QPainterPath, QPen

from ui.widgets.empty_state import EmptyState


# ── Color utilities ────────────────────────────────────────────────────────

def availability_color(available: int, total: int) -> str:
    """Return hex color based on availability ratio."""
    if total == 0:
        return "#ADB5BD"
    ratio = available / total
    if ratio >= 0.6:
        return "#28A745"
    if ratio >= 0.2:
        return "#F57C00"
    return "#DC3545"


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    """Convert '#RRGGBB' to (r, g, b) integers."""
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


# ── Table Header ───────────────────────────────────────────────────────────

class TableHeader(QFrame):
    """Column header row for data tables."""

    def __init__(self, columns: list[tuple[str, int]], parent=None):
        super().__init__(parent)
        self.setObjectName("table_header_row")
        self.setFixedHeight(40)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(0)

        for label, stretch in columns:
            lbl = QLabel(label.upper())
            lbl.setObjectName("table_header_cell")
            lbl.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            lbl.setStyleSheet("color: #9BA3AE; background: transparent; letter-spacing: 0.5px;")
            layout.addWidget(lbl, stretch)


# ── Table Row ──────────────────────────────────────────────────────────────

class TableRow(QFrame):
    """Individual data row with cells."""

    def __init__(self, cells: list[tuple[str | QWidget, int]], parent=None):
        super().__init__(parent)
        self.setObjectName("table_row")
        self.setFixedHeight(52)
        self.setStyleSheet("""
            QFrame#table_row {
                background: white;
                border-bottom: 1px solid #F1F3F5;
            }
            QFrame#table_row:hover {
                background: #F8FAFD;
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(0)

        for i, (item, stretch) in enumerate(cells):
            if isinstance(item, str):
                lbl = QLabel(item)
                lbl.setObjectName("table_cell")
                lbl.setFont(QFont("Segoe UI", 12))
                if i == 0:
                    # ID column: subtle monospace style
                    lbl.setStyleSheet(
                        "color: #6C757D; background: transparent; "
                        "font-family: 'Consolas', 'Courier New', monospace; font-size: 12px;"
                    )
                else:
                    lbl.setStyleSheet("color: #212529; background: transparent;")
                layout.addWidget(lbl, stretch)
            else:
                layout.addWidget(item, stretch)


# ── Data Table Container ───────────────────────────────────────────────────

class DataTable(QFrame):
    """Complete table with header, scrollable rows, and empty state support."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("data_table")
        # Styled via QSS (#data_table selector)

        self._root = QVBoxLayout(self)
        self._root.setContentsMargins(0, 0, 0, 0)
        self._root.setSpacing(0)

        self._header: TableHeader | None = None

        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll.setStyleSheet("""
            QScrollArea { background: transparent; border: none; }
            QScrollBar:vertical {
                background: #F8F9FA; width: 6px; border-radius: 3px;
            }
            QScrollBar::handle:vertical {
                background: #DEE2E6; border-radius: 3px; min-height: 30px;
            }
            QScrollBar::handle:vertical:hover { background: #ADB5BD; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        """)

        self._rows_widget = QWidget()
        self._rows_widget.setStyleSheet("background: transparent;")
        self._rows_layout = QVBoxLayout(self._rows_widget)
        self._rows_layout.setContentsMargins(0, 0, 0, 0)
        self._rows_layout.setSpacing(0)
        self._rows_layout.addStretch()

        self._scroll.setWidget(self._rows_widget)
        self._root.addWidget(self._scroll)

    def set_header(self, columns: list[tuple[str, int]]):
        if self._header:
            self._header.deleteLater()
        self._header = TableHeader(columns, self)
        self._root.insertWidget(0, self._header)

    def clear_rows(self):
        """Remove all rows and EmptyState widgets (safe to call repeatedly)."""
        while self._rows_layout.count() > 1:
            item = self._rows_layout.takeAt(0)
            widget = item.widget() if item else None
            if widget and isinstance(widget, (TableRow, EmptyState)):
                widget.deleteLater()

    def add_row(self, cells: list[tuple[str | QWidget, int]]):
        row = TableRow(cells, self._rows_widget)
        self._rows_layout.insertWidget(self._rows_layout.count() - 1, row)

    def show_empty(self, preset: str):
        """Clear rows and show empty state (safe to call multiple times)."""
        self.clear_rows()
        empty = EmptyState(preset=preset)
        self._rows_layout.insertWidget(self._rows_layout.count() - 1, empty)

    def row_count(self) -> int:
        return sum(
            1 for i in range(self._rows_layout.count())
            if isinstance(self._rows_layout.itemAt(i).widget(), TableRow)
        )


# ── Availability Pill (internal, painted) ──────────────────────────────────

class _AvailabilityPill(QWidget):
    """
    Fixed-size pill drawn entirely via QPainter.

    Visual layers (bottom → top):
      1. Light tinted background  (color @ 8% opacity)
      2. Progress fill            (color @ 17% opacity, width ∝ ratio)
      3. Subtle border            (color @ 40% opacity)
      4. "X/Y" text              (color darkened 15%)

    Using QColor(r,g,b,alpha) — NOT 8-digit hex (unsupported in Qt QSS).
    """

    _W = 120
    _H = 30
    _RADIUS = 7.0

    def __init__(self, available: int, total: int, parent=None):
        super().__init__(parent)
        self._available = available
        self._total = total
        self.setFixedSize(self._W, self._H)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, False)

    def update_values(self, available: int, total: int):
        self._available = available
        self._total = total
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        ratio = self._available / max(self._total, 1)
        r, g, b = hex_to_rgb(availability_color(self._available, self._total))

        outer = QRectF(0.5, 0.5, self._W - 1, self._H - 1)

        # ── Pill clip path ───────────────────────────────────────
        clip_path = QPainterPath()
        clip_path.addRoundedRect(outer, self._RADIUS, self._RADIUS)

        # ── 1. Background ────────────────────────────────────────
        painter.fillPath(clip_path, QColor(r, g, b, 20))

        # ── 2. Progress fill ─────────────────────────────────────
        if ratio > 0:
            fill_w = max(float(self._W - 1) * ratio, self._RADIUS * 2)
            fill_rect = QRectF(0.5, 0.5, fill_w, self._H - 1)
            fill_path = QPainterPath()
            fill_path.addRoundedRect(fill_rect, self._RADIUS, self._RADIUS)
            painter.fillPath(fill_path.intersected(clip_path), QColor(r, g, b, 44))

        # ── 3. Border ────────────────────────────────────────────
        painter.setPen(QPen(QColor(r, g, b, 100), 1.0))
        painter.drawPath(clip_path)

        # ── 4. Text ──────────────────────────────────────────────
        text_color = QColor(r, g, b).darker(118)
        painter.setPen(text_color)
        painter.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        painter.drawText(
            QRect(0, 0, self._W, self._H),
            Qt.AlignmentFlag.AlignCenter,
            f"{self._available}/{self._total}",
        )

        painter.end()


# ── Availability Badge (public) ────────────────────────────────────────────

class AvailabilityBadge(QWidget):
    """
    Expanding container that holds a fixed-size _AvailabilityPill.

    The outer widget takes the column's stretch space; the pill stays
    compact (120×30 px) and is aligned to the left within that space.

    This fixes the stretching bug where the badge filled the full
    column width as a solid-colored bar.
    """

    def __init__(self, available: int, total: int, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background: transparent;")

        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        lay.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        self._pill = _AvailabilityPill(available, total)
        lay.addWidget(self._pill)

    def update_values(self, available: int, total: int):
        self._pill.update_values(available, total)


# ── Stat Chip ──────────────────────────────────────────────────────────────

class StatChip(QFrame):
    """
    Card-style status indicator.

    Layout:  ● [bold count] [label]
    Styled with a colored left accent border + white card background.
    """

    def __init__(self, dot_color: str, label: str, value: int = 0, parent=None):
        super().__init__(parent)
        self.setObjectName("stat_chip")
        self._label_text = label
        self._dot_color = dot_color

        self._apply_style(dot_color)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(10, 7, 14, 7)
        lay.setSpacing(6)

        # Dot
        dot = QLabel("●")
        dot.setFont(QFont("Segoe UI", 9))
        dot.setStyleSheet(f"color: {dot_color}; background: transparent;")
        dot.setFixedWidth(13)
        dot.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred)
        lay.addWidget(dot)

        # Count (bold, colored)
        self._count_lbl = QLabel(str(value))
        self._count_lbl.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        self._count_lbl.setStyleSheet(f"color: {dot_color}; background: transparent;")
        self._count_lbl.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred)
        lay.addWidget(self._count_lbl)

        # Label (gray, smaller)
        self._label_lbl = QLabel(label)
        self._label_lbl.setFont(QFont("Segoe UI", 11))
        self._label_lbl.setStyleSheet("color: #6C757D; background: transparent;")
        lay.addWidget(self._label_lbl)

    def _apply_style(self, color: str):
        self.setStyleSheet(f"""
            QFrame#stat_chip {{
                background: white;
                border: 1px solid #E9ECEF;
                border-left: 3px solid {color};
                border-radius: 7px;
            }}
        """)

    def set_value(self, value: int):
        self._count_lbl.setText(str(value))

    def set_color(self, color: str):
        self._dot_color = color
        self._apply_style(color)
        self._count_lbl.setStyleSheet(f"color: {color}; background: transparent;")


# ── Stats Bar ──────────────────────────────────────────────────────────────

class StatsBar(QWidget):
    """Horizontal bar of StatChip cards."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background: transparent;")

        self._layout = QHBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(10)
        self._chips: dict[str, StatChip] = {}
        self._layout.addStretch()

    def add_stat(self, key: str, dot_color: str, label: str, value: int = 0):
        chip = StatChip(dot_color, label, value)
        self._chips[key] = chip
        self._layout.insertWidget(self._layout.count() - 1, chip)

    def set_value(self, key: str, value: int):
        if key in self._chips:
            self._chips[key].set_value(value)

    def get_chip(self, key: str) -> StatChip | None:
        return self._chips.get(key)


# ── Quick demo ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication

    app = QApplication(sys.argv)

    from ui.widgets.status_badge import StatusBadge
    from ui.widgets.action_buttons import SeriesActions

    window = QWidget()
    window.setWindowTitle("DataTable — Improved Demo")
    window.setStyleSheet("background: #F0F2F5;")
    window.resize(1000, 600)

    layout = QVBoxLayout(window)
    layout.setContentsMargins(20, 20, 20, 20)
    layout.setSpacing(16)

    stats = StatsBar()
    stats.add_stat("available", "#28A745", "Available", 65)
    stats.add_stat("rented",    "#DC3545", "Rented",    18)
    stats.add_stat("cleaning",  "#9C27B0", "Cleaning",  12)
    stats.add_stat("damaged",   "#495057", "Damaged",    5)
    layout.addWidget(stats)

    table = DataTable()
    table.set_header([
        ("ID", 1), ("Name", 3), ("Category", 2),
        ("Total", 1), ("Available", 2), ("Actions", 2),
    ])

    for item_id, name, cat, avail, total in [
        ("s15", "Classic Navy Blue", "Costume",   12, 18),
        ("s7",  "Luxury Black Eve",  "Costume",   10, 15),
        ("s3",  "Modern Gray",       "Costume",    6, 20),
        ("s11", "Charcoal Classic",  "Costume",    1,  9),
        ("ch1", "Slim Fit White",    "Chemise",    8, 10),
        ("sh2", "Brown Derby",       "Chaussures", 1,  4),
        ("ac3", "Cravate (Black)",   "Accessoire", 4,  4),
        ("ac4", "Cravate (Red)",     "Accessoire", 0,  2),
    ]:
        actions = SeriesActions()
        table.add_row([
            (item_id, 1),
            (name, 3),
            (cat, 2),
            (str(total), 1),
            (AvailabilityBadge(avail, total), 2),
            (actions, 2),
        ])

    layout.addWidget(table, 1)
    window.show()
    sys.exit(app.exec())