"""
Date Range Selector Widget
ui/widgets/date_range_selector.py

Usage:
    selector = DateRangeSelector(parent=self)
    selector.range_changed.connect(lambda start, end: print(start, end))

    # Get values:
    start, end = selector.get_range()           # (QDate, QDate) or (None, None)
    start_str, end_str = selector.get_range_str()  # ("2026-03-10", "2026-03-15")

    # Set values:
    selector.set_range(QDate(2026, 3, 10), QDate(2026, 3, 15))
    selector.clear()
"""

from __future__ import annotations

from typing import Optional, Tuple

from PyQt6.QtCore import (
    Qt, QDate, QRect, QPoint, pyqtSignal,
)
from PyQt6.QtGui import (
    QPainter, QColor, QFont, QPen,
    QPainterPath, QFontDatabase,
)
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton,
    QFrame, QSizePolicy, QApplication,
    QGraphicsDropShadowEffect,
)


# ─────────────────────────────────────────────────────────────────────────────
#  DESIGN TOKENS  (matches planv3.md / style.qss)
# ─────────────────────────────────────────────────────────────────────────────
PRIMARY      = QColor("#1C2C55")
PRIMARY_DARK = QColor("#141f3d")
ACCENT       = QColor("#3B6DBF")
SUCCESS      = QColor("#28A745")
DANGER       = QColor("#DC3545")
BORDER       = QColor("#DEE2E6")
BG_PAGE      = QColor("#F5F7FA")
BG_INPUT     = QColor("#F8F9FA")
BG_CARD      = QColor("#FFFFFF")
TEXT         = QColor("#212529")
MUTED        = QColor("#6C757D")
RANGE_MID    = QColor(59, 109, 191, 35)
HOVER_BG     = QColor(59, 109, 191, 20)
TODAY_RING   = QColor("#3B6DBF")
RADIUS_INPUT = 7

FONT = "Poppins"

_MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]
_DAYS = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]


# ─────────────────────────────────────────────────────────────────────────────
#  SINGLE-MONTH CALENDAR
# ─────────────────────────────────────────────────────────────────────────────
class _MonthCalendar(QWidget):
    date_clicked  = pyqtSignal(QDate)
    hover_changed = pyqtSignal(QDate)

    _CW = 34 # cell width
    _CH = 32 # cell height
    _DH = 24 # day-of-week header height
    _PX = 6 # horizontal padding

    def __init__(self, year: int, month: int, parent=None):
        super().__init__(parent)
        self._year  = year
        self._month = month
        self._start : Optional[QDate] = None
        self._end   : Optional[QDate] = None
        self._hover : Optional[QDate] = None

        w = 7 * self._CW + 2 * self._PX
        h = self._DH + 6 * self._CH + 4   # _HH removed
        self.setFixedSize(w, h)
        self.setMouseTracking(True)

    def set_display(self, year: int, month: int):
        self._year, self._month = year, month
        self.update()

    def set_selection(self, start: Optional[QDate], end: Optional[QDate]):
        self._start, self._end = start, end
        self.update()

    def set_hover(self, d: Optional[QDate]):
        self._hover = d
        self.update()

    def _cell_rect(self, col: int, row: int) -> QRect:
        x = self._PX + col * self._CW
        y = self._DH + row * self._CH   # _HH is 0, no offset needed
        return QRect(x, y, self._CW, self._CH)

    def _date_at(self, pos: QPoint) -> Optional[QDate]:
        first_dow   = QDate(self._year, self._month, 1).dayOfWeek()
        days_in     = QDate(self._year, self._month, 1).daysInMonth()
        for row in range(6):
            for col in range(7):
                r = self._cell_rect(col, row)
                if r.contains(pos):
                    day_idx = row * 7 + col - (first_dow - 1) + 1
                    if 1 <= day_idx <= days_in:
                        return QDate(self._year, self._month, day_idx)
        return None

    def mouseMoveEvent(self, e):
        d = self._date_at(e.pos())
        if d != self._hover:
            self._hover = d
            self.hover_changed.emit(d or QDate())
            self.update()

    def leaveEvent(self, _):
        self._hover = None
        self.hover_changed.emit(QDate())
        self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            d = self._date_at(e.pos())
            if d and d.isValid():
                self.date_clicked.emit(d)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        today = QDate.currentDate()
        W     = self.width()
        p.fillRect(self.rect(), BG_CARD)

        # day-of-week row (starts at y=0, no gap above)
        p.setFont(QFont(FONT, 10, QFont.Weight.Medium))
        for i, name in enumerate(_DAYS):
            x = self._PX + i * self._CW
            r = QRect(x, 0, self._CW, self._DH)
            p.setPen(DANGER if name in ("Sa", "Su") else MUTED)
            p.drawText(r, Qt.AlignmentFlag.AlignCenter, name)

        # separator line under DOW
        p.setPen(QPen(BORDER, 1))
        y_sep = self._DH - 1
        p.drawLine(self._PX, y_sep, W - self._PX, y_sep)

        first_dow = QDate(self._year, self._month, 1).dayOfWeek()
        days_in   = QDate(self._year, self._month, 1).daysInMonth()

        # effective end for live preview
        eff_end = self._end
        if self._start and not self._end and self._hover and self._hover.isValid():
            eff_end = self._hover if self._hover >= self._start else None

        for row in range(6):
            for col in range(7):
                day_idx = row * 7 + col - (first_dow - 1) + 1
                if not (1 <= day_idx <= days_in):
                    continue

                d    = QDate(self._year, self._month, day_idx)
                rect = self._cell_rect(col, row)
                cx   = rect.x() + rect.width()  // 2
                cy   = rect.y() + rect.height() // 2

                is_today   = (d == today)
                is_hover   = (d == self._hover)
                is_start   = False
                is_end     = False
                in_range   = False

                if self._start and eff_end:
                    lo = min(self._start, eff_end)
                    hi = max(self._start, eff_end)
                    in_range = (lo <= d <= hi)
                    is_start = (d == lo)
                    is_end   = (d == hi)
                elif self._start and d == self._start:
                    is_start = True

                is_selected = is_start or is_end

                # range band (horizontal pill tails)
                if in_range and not (is_start and is_end):
                    band = QRect(rect.x(), rect.y() + 5, rect.width(), rect.height() - 10)
                    if is_start:
                        p.fillRect(QRect(cx, band.y(), band.right() - cx + 1, band.height()), RANGE_MID)
                    elif is_end:
                        p.fillRect(QRect(band.x(), band.y(), cx - band.x(), band.height()), RANGE_MID)
                    else:
                        p.fillRect(band, RANGE_MID)

                # circle
                R = 12
                if is_selected:
                    path = QPainterPath()
                    path.addEllipse(cx - R, cy - R, R * 2, R * 2)
                    p.fillPath(path, PRIMARY)
                    p.setPen(Qt.PenStyle.NoPen)

                elif is_today:
                    p.setBrush(Qt.BrushStyle.NoBrush)
                    p.setPen(QPen(TODAY_RING, 1.6))
                    path = QPainterPath()
                    path.addEllipse(cx - R, cy - R, R * 2, R * 2)
                    p.drawPath(path)

                elif is_hover and not in_range:
                    path = QPainterPath()
                    path.addEllipse(cx - R, cy - R, R * 2, R * 2)
                    p.fillPath(path, HOVER_BG)

                # text
                is_we = col in (5, 6)
                if is_selected:
                    p.setPen(QColor("#FFFFFF"))
                elif is_today:
                    p.setPen(TODAY_RING)
                elif is_we:
                    p.setPen(QColor(220, 53, 69, 170))
                else:
                    p.setPen(TEXT)

                w = QFont.Weight.DemiBold if (is_selected or is_today) else QFont.Weight.Normal
                p.setFont(QFont(FONT, 11, w))
                p.drawText(rect, Qt.AlignmentFlag.AlignCenter, str(day_idx))

        p.end()


# ─────────────────────────────────────────────────────────────────────────────
#  NAV BUTTON
# ─────────────────────────────────────────────────────────────────────────────
class _NavBtn(QWidget):
    clicked = pyqtSignal()

    def __init__(self, direction: str, parent=None):
        super().__init__(parent)
        self.setObjectName("DateRangeNavButton")
        self._dir   = direction
        self._hover = False
        self.setFixedSize(24, 24)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMouseTracking(True)

    def enterEvent(self, _): self._hover = True;  self.update()
    def leaveEvent(self, _): self._hover = False; self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        cx, cy = self.width() // 2, self.height() // 2
        R = 10

        if self._hover:
            bg = QPainterPath()
            bg.addEllipse(cx - R, cy - R, R * 2, R * 2)
            p.fillPath(bg, QColor(255, 255, 255, 50))

        # Use white for arrows on blue header
        pen = QPen(QColor("#FFFFFF"), 1.5)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        s = 4
        if self._dir == "left":
            p.drawLine(cx + s, cy - s, cx - s, cy)
            p.drawLine(cx - s, cy, cx + s, cy + s)
        else:
            p.drawLine(cx - s, cy - s, cx + s, cy)
            p.drawLine(cx + s, cy, cx - s, cy + s)
        p.end()


# ─────────────────────────────────────────────────────────────────────────────
#  FLOATING POPUP  (two-month view)
# ─────────────────────────────────────────────────────────────────────────────
class _CalendarPopup(QFrame):
    range_committed = pyqtSignal(QDate, QDate)
    closed          = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent, Qt.WindowType.Popup)
        self.setObjectName("CalendarPopup")
        self.setFrameShape(QFrame.Shape.NoFrame)

        today        = QDate.currentDate()
        self._left_y = today.year()
        self._left_m = today.month()
        self._start  : Optional[QDate] = None
        self._end    : Optional[QDate] = None
        self._step   = 0   # 0=pick start, 1=pick end

        self._build()
        self._drop_shadow()

    def _right_ym(self) -> Tuple[int, int]:
        m = self._left_m + 1
        y = self._left_y + (m - 1) // 12
        m = ((m - 1) % 12) + 1
        return y, m

    # ── build UI ─────────────────────────────────────────────────────────────
    def _build(self):
        self.setStyleSheet("")  # Use styles from QSS

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 10)
        root.setSpacing(0)

        # ── header with nav row ─────────────────────────────────────────────
        header = QFrame()
        header.setObjectName("date_header")
        header.setFixedHeight(42)
        
        nav = QHBoxLayout(header)
        nav.setContentsMargins(10, 0, 10, 0)
        nav.setSpacing(4)

        self._btn_prev  = _NavBtn("left")
        self._btn_prev.setFixedSize(24, 24)
        self._lbl_left  = QLabel()
        self._lbl_left.setObjectName("MonthTitle")
        self._lbl_left.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._lbl_right = QLabel()
        self._lbl_right.setObjectName("MonthTitle")
        self._lbl_right.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._btn_next  = _NavBtn("right")
        self._btn_next.setFixedSize(24, 24)

        nav.addWidget(self._btn_prev)
        nav.addWidget(self._lbl_left, 1)
        nav.addSpacing(4)
        nav.addWidget(self._lbl_right, 1)
        nav.addWidget(self._btn_next)
        root.addWidget(header)
        root.addSpacing(8)

        # ── calendars ────────────────────────────────────────────────────
        cal_row = QHBoxLayout()
        cal_row.setContentsMargins(10, 0, 10, 0)
        cal_row.setSpacing(6)

        self._cal_l = _MonthCalendar(self._left_y, self._left_m)
        self._cal_r = _MonthCalendar(*self._right_ym())

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setStyleSheet(f"background: {BORDER.name()};")
        sep.setFixedWidth(1)

        cal_row.addWidget(self._cal_l)
        cal_row.addWidget(sep)
        cal_row.addWidget(self._cal_r)
        root.addLayout(cal_row)

        # ── footer ────────────────────────────────────────────────────────
        root.addSpacing(6)
        foot = QHBoxLayout()
        foot.setContentsMargins(10, 0, 10, 0)
        foot.setSpacing(6)

        self._btn_clear = QPushButton("Clear")
        self._btn_clear.setObjectName("date_clear_btn")
        self._btn_clear.setCursor(Qt.CursorShape.PointingHandCursor)

        self._btn_apply = QPushButton("Apply Range")
        self._btn_apply.setObjectName("date_apply_btn")
        self._btn_apply.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_apply.setEnabled(False)

        foot.addStretch()
        foot.addWidget(self._btn_clear)
        foot.addWidget(self._btn_apply)
        root.addLayout(foot)

        # signals
        self._btn_prev.clicked.connect(self._go_prev)
        self._btn_next.clicked.connect(self._go_next)
        self._cal_l.date_clicked.connect(self._on_click)
        self._cal_r.date_clicked.connect(self._on_click)
        self._cal_l.hover_changed.connect(self._on_hover)
        self._cal_r.hover_changed.connect(self._on_hover)
        self._btn_clear.clicked.connect(self._on_clear)
        self._btn_apply.clicked.connect(self._on_apply)

        self._refresh()
        self.adjustSize()

    def _drop_shadow(self):
        sh = QGraphicsDropShadowEffect(self)
        sh.setBlurRadius(36)
        sh.setOffset(0, 8)
        sh.setColor(QColor(0, 0, 0, 40))
        self.setGraphicsEffect(sh)

    # ── month navigation ─────────────────────────────────────────────────────
    def _go_prev(self):
        m = self._left_m - 1
        if m < 1:
            m, self._left_y = 12, self._left_y - 1
        self._left_m = m
        self._refresh()

    def _go_next(self):
        m = self._left_m + 1
        if m > 12:
            m, self._left_y = 1, self._left_y + 1
        self._left_m = m
        self._refresh()

    def _refresh(self):
        ry, rm = self._right_ym()
        self._lbl_left.setText(f"{_MONTHS[self._left_m - 1]}  {self._left_y}")
        self._lbl_right.setText(f"{_MONTHS[rm - 1]}  {ry}")
        self._cal_l.set_display(self._left_y, self._left_m)
        self._cal_r.set_display(ry, rm)
        self._sync()

    def _sync(self, eff_end: Optional[QDate] = None):
        e = eff_end if eff_end else self._end
        self._cal_l.set_selection(self._start, e)
        self._cal_r.set_selection(self._start, e)

    # ── date selection ───────────────────────────────────────────────────────
    def _on_click(self, d: QDate):
        if self._step == 0 or self._start is None:
            self._start = d
            self._end   = None
            self._step  = 1
            self._btn_apply.setEnabled(False)
        else:
            if d < self._start:
                self._start, self._end = d, self._start
            else:
                self._end = d
            self._step = 0
            self._btn_apply.setEnabled(True)
        self._sync()

    def _on_hover(self, d: QDate):
        self._cal_l.set_hover(d if d.isValid() else None)
        self._cal_r.set_hover(d if d.isValid() else None)
        eff = None
        if self._step == 1 and self._start and d.isValid() and d >= self._start:
            eff = d
        self._sync(eff)

    def _on_clear(self):
        self._start = None
        self._end   = None
        self._step  = 0
        self._btn_apply.setEnabled(False)
        self._sync()

    def _on_apply(self):
        if self._start and self._end:
            self.range_committed.emit(self._start, self._end)
            self.close()

    def prefill(self, start: Optional[QDate], end: Optional[QDate]):
        self._start, self._end = start, end
        self._step = 0
        if start and end:
            self._btn_apply.setEnabled(True)
        self._sync()


# ─────────────────────────────────────────────────────────────────────────────
#  TRIGGER FIELD  (the clickable date-range display bar)
# ─────────────────────────────────────────────────────────────────────────────
class _FieldWidget(QWidget):
    clicked = pyqtSignal()
    _H = 42

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("DateRangeField")
        self._start   : Optional[QDate] = None
        self._end     : Optional[QDate] = None
        self._hover    = False
        self._focused  = False
        self.setFixedHeight(self._H)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_range(self, s: Optional[QDate], e: Optional[QDate]):
        self._start, self._end = s, e
        self.update()

    def set_focused(self, v: bool):
        self._focused = v
        self.update()

    def enterEvent(self, _): self._hover = True;  self.update()
    def leaveEvent(self, _): self._hover = False; self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        W, H = self.width(), self.height()

        # border + fill
        border_c = PRIMARY if self._focused else (ACCENT if self._hover else BORDER)
        border_w = 1.8 if self._focused else 1.0

        path = QPainterPath()
        path.addRoundedRect(0.5, 0.5, W - 1, H - 1, RADIUS_INPUT, RADIUS_INPUT)
        p.fillPath(path, QColor("#FFFFFF") if self._hover else BG_INPUT)
        p.setPen(QPen(border_c, border_w))
        p.drawPath(path)

        # calendar icon
        ix, iy = 12, (H - 16) // 2
        p.setPen(QPen(PRIMARY if self._focused else MUTED, 1.3))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(ix, iy, 16, 14, 2, 2)
        # header band
        hdr = QPainterPath()
        hdr.addRoundedRect(ix, iy, 16, 5, 2, 0)
        p.fillPath(hdr, PRIMARY if self._focused else MUTED)
        # dot grid
        dot = QColor(100, 110, 130, 130)
        for r in range(2):
            for c in range(3):
                p.fillRect(ix + 2 + c * 5, iy + 7 + r * 4, 2, 2, dot)

        # text
        tx   = ix + 16 + 10
        tw   = W - tx - 20
        trec = QRect(tx, 0, tw, H)

        if self._start and self._end:
            p.setFont(QFont(FONT, 11, QFont.Weight.Medium))
            p.setPen(TEXT)
            p.drawText(
                trec, Qt.AlignmentFlag.AlignVCenter,
                f"{self._start.toString('d MMM yyyy')}  →  {self._end.toString('d MMM yyyy')}"
            )
        elif self._start:
            p.setFont(QFont(FONT, 11, QFont.Weight.Medium))
            p.setPen(TEXT)
            p.drawText(trec, Qt.AlignmentFlag.AlignVCenter,
                       f"{self._start.toString('d MMM yyyy')}  →  …")
        else:
            p.setFont(QFont(FONT, 11))
            p.setPen(MUTED)
            p.drawText(trec, Qt.AlignmentFlag.AlignVCenter, "Select date range…")

        # chevron
        cx = W - 14
        cy = H // 2
        pen = QPen(PRIMARY if self._focused else MUTED, 1.5)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        p.setPen(pen)
        p.drawLine(cx - 4, cy - 3, cx, cy + 2)
        p.drawLine(cx, cy + 2, cx + 4, cy - 3)
        p.end()


# ─────────────────────────────────────────────────────────────────────────────
#  PUBLIC API WIDGET
# ─────────────────────────────────────────────────────────────────────────────
class DateRangeSelector(QWidget):
    """
    Drop-in date range picker matching the Costume Rental design system.

    Signals
    -------
    range_changed(QDate, QDate)   emitted after user confirms a range
    cleared()                     emitted when the selection is cleared

    Methods
    -------
    get_range()        -> (QDate | None, QDate | None)
    get_range_str()    -> (str | None, str | None)   ISO yyyy-MM-dd
    set_range(s, e)    pre-fill programmatically
    clear()            reset selection
    has_range() -> bool
    """

    range_changed = pyqtSignal(QDate, QDate)
    cleared       = pyqtSignal()

    def __init__(self, label: str = "Date Range", parent=None):
        super().__init__(parent)
        self._start  : Optional[QDate] = None
        self._end    : Optional[QDate] = None
        self._popup  : Optional[_CalendarPopup] = None
        self._build(label)

    def _build(self, label_text: str):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(5)

        if label_text:
            lbl = QLabel(label_text)
            lbl.setObjectName("date_range_label")
            lay.addWidget(lbl)

        row = QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(6)

        self._field = _FieldWidget()
        self._field.clicked.connect(self._toggle)

        self._x_btn = QPushButton("×")
        self._x_btn.setObjectName("date_remove_btn")
        self._x_btn.setFixedSize(28, 28)
        self._x_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._x_btn.setVisible(False)
        self._x_btn.clicked.connect(self.clear)

        row.addWidget(self._field)
        row.addWidget(self._x_btn)
        lay.addLayout(row)

    def _toggle(self):
        if self._popup and self._popup.isVisible():
            self._popup.close()
        else:
            self._open()

    def _open(self):
        self._field.set_focused(True)
        popup = _CalendarPopup(self.window())
        popup.prefill(self._start, self._end)
        popup.range_committed.connect(self._commit)
        popup.closed.connect(lambda: self._field.set_focused(False))
        self._popup = popup

        # position below the field
        pos    = self._field.mapToGlobal(QPoint(0, self._field.height() + 4))
        popup.adjustSize()
        screen = QApplication.primaryScreen().availableGeometry()
        x, y   = pos.x(), pos.y()
        if x + popup.width()  > screen.right():
            x = screen.right() - popup.width() - 8
        if y + popup.height() > screen.bottom():
            y = pos.y() - self._field.height() - 4 - popup.height()

        popup.move(x, y)
        popup.show()
        popup.raise_()

    def _commit(self, start: QDate, end: QDate):
        self._start, self._end = start, end
        self._field.set_range(start, end)
        self._x_btn.setVisible(True)
        self.range_changed.emit(start, end)

    # ── public ───────────────────────────────────────────────────────────────
    def get_range(self) -> Tuple[Optional[QDate], Optional[QDate]]:
        return self._start, self._end

    def get_range_str(self) -> Tuple[Optional[str], Optional[str]]:
        if self._start and self._end:
            return (self._start.toString("yyyy-MM-dd"),
                    self._end.toString("yyyy-MM-dd"))
        return None, None

    def set_range(self, start: QDate, end: QDate):
        self._start, self._end = start, end
        self._field.set_range(start, end)
        self._x_btn.setVisible(True)

    def clear(self):
        self._start = self._end = None
        self._field.set_range(None, None)
        self._x_btn.setVisible(False)
        self.cleared.emit()
        if self._popup:
            self._popup.close()

    def has_range(self) -> bool:
        return bool(self._start and self._end)

    def start_date(self) -> Optional[QDate]:
        return self._start

    def end_date(self) -> Optional[QDate]:
        return self._end


# ─────────────────────────────────────────────────────────────────────────────
#  QUICK DEMO  (python date_range_selector.py)
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import sys, os, glob

    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # try to load Poppins from common locations
    for search in [
        os.path.join(os.path.dirname(__file__), "**", "Poppins*.ttf"),
        os.path.expanduser("~/fonts/Poppins*.ttf"),
        "/usr/share/fonts/**/Poppins*.ttf",
    ]:
        for f in glob.glob(search, recursive=True):
            QFontDatabase.addApplicationFont(f)

    win = QWidget()
    win.setWindowTitle("DateRangeSelector — Demo")
    win.setStyleSheet(f"background: {BG_PAGE.name()};")
    win.resize(560, 200)

    lay = QVBoxLayout(win)
    lay.setContentsMargins(36, 30, 36, 30)
    lay.setSpacing(20)

    # ── widget 1: Rental Period ──────────────────────────────────────────────
    dr1 = DateRangeSelector("Rental Period", win)
    dr1.range_changed.connect(
        lambda s, e: print(f"[Rental Period] {s.toString('yyyy-MM-dd')} → {e.toString('yyyy-MM-dd')}")
    )

    # ── widget 2: no label ───────────────────────────────────────────────────
    dr2 = DateRangeSelector("", win)
    dr2.range_changed.connect(
        lambda s, e: print(f"[No-label] {s.toString('yyyy-MM-dd')} → {e.toString('yyyy-MM-dd')}")
    )

    lay.addWidget(dr1)
    lay.addWidget(dr2)
    lay.addStretch()

    win.show()
    sys.exit(app.exec())
