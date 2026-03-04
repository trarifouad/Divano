"""
reservation_detail_view.py
--------------------------
Full-page detail view for a single reservation.

Layout:
  ┌─ Fixed header (70px) ─────────────────────────────────────────────────┐
  │  [← Back]   Reservation #234   Ahmed Ben Ali · 15–18 Mar · 3 days    │
  │                                               [Confirmed ●]  [LATE]   │
  ├─ Scrollable body ──────────────────────────────────────────────────────┤
  │  [CLIENT card]         [PIECES card]                                   │
  │  [DATES card]          [PAYMENT card]                                  │
  │  [PAYMENT HISTORY card — full width]                                   │
  │  [NOTES card — full width, if notes exist]                             │
  ├─ Fixed action bar (64px) ──────────────────────────────────────────────┤
  │  ⚠ N days overdue    [Action buttons per status]                      │
  └────────────────────────────────────────────────────────────────────────┘

Status → buttons:
  unconfirmed  → [💰 Collect Deposit]  [✏ Edit]  [✕ Cancel]
  confirmed    → [→ Check Out]         [✏ Edit]  [✕ Cancel]
  picked_up    → [← Check In]          (+ late warning if overdue)
  returned     → (no actions)
  cancelled    → (no actions)

Signals:
  go_back, request_deposit(int), request_checkout(int),
  request_checkin(int), request_edit(int), request_cancel(int),
  request_payment(int)

QSS additions required in style.qss
  → see bottom of this file: "# ── QSS ADDITIONS ──"
"""

from __future__ import annotations

from datetime import date, timedelta

from PyQt6.QtCore    import Qt, pyqtSignal, QRect, QRectF
from PyQt6.QtGui     import QFont, QPainter, QColor, QPainterPath, QPen
from PyQt6.QtWidgets import (
    QWidget, QFrame, QLabel, QPushButton,
    QHBoxLayout, QVBoxLayout, QScrollArea, QSizePolicy,
)

import qtawesome as qta

from ui.widgets.status_badge   import StatusBadge, ConditionBadge
from ui.widgets.action_buttons import Btn


# ═══════════════════════════════════════════════════════════════════════════
#  DESIGN TOKENS  (mirrors actual style.qss values)
# ═══════════════════════════════════════════════════════════════════════════

_NAVY    = "#1C2C55"
_MUTED   = "#6C757D"
_BORDER  = "#EAEDF1"
_BG_PAGE = "#F5F7FA"

def _font(size: int, weight: QFont.Weight = QFont.Weight.Normal) -> QFont:
    return QFont("Poppins", size, weight)


# ═══════════════════════════════════════════════════════════════════════════
#  PRIVATE HELPERS
# ═══════════════════════════════════════════════════════════════════════════

def _make_card() -> tuple[QFrame, QVBoxLayout]:
    """White card matching #section_frame from style.qss."""
    card = QFrame()
    card.setObjectName("section_frame")
    lay = QVBoxLayout(card)
    lay.setContentsMargins(20, 18, 20, 18)
    lay.setSpacing(0)
    return card, lay


def _card_title(text: str) -> QLabel:
    """Uppercase section header — reuses #section_title from QSS."""
    lbl = QLabel(text.upper())
    lbl.setObjectName("section_title")
    lbl.setFont(_font(9, QFont.Weight.Bold))
    return lbl


def _label(text: str) -> QLabel:
    lbl = QLabel(text)
    lbl.setObjectName("res_det_label")
    lbl.setFont(_font(10))
    return lbl


def _value(text: str) -> QLabel:
    lbl = QLabel(text)
    lbl.setObjectName("res_det_value")
    lbl.setFont(_font(10))
    return lbl


def _divider() -> QFrame:
    line = QFrame()
    line.setObjectName("res_det_divider")
    line.setFrameShape(QFrame.Shape.HLine)
    line.setFixedHeight(1)
    return line


def _field_row(label: str, value: str) -> QHBoxLayout:
    row = QHBoxLayout()
    row.setContentsMargins(0, 4, 0, 4)
    row.setSpacing(8)
    lbl = _label(label)
    lbl.setFixedWidth(86)
    row.addWidget(lbl)
    row.addWidget(_value(value))
    row.addStretch()
    return row


# ═══════════════════════════════════════════════════════════════════════════
#  PAYMENT PROGRESS BAR  (custom QPainter — QProgressBar can't be themed
#  reliably for rounded corners + tri-state color)
# ═══════════════════════════════════════════════════════════════════════════

_PAY_COLORS = {
    "unpaid":  ("#DC3545", "#FDECEA"),
    "partial": ("#FD7E14", "#FFF3E0"),
    "paid":    ("#28A745", "#E8F5E9"),
}


class _PaymentBar(QWidget):
    """10px tall rounded progress bar for payment status."""

    _H = 10
    _R = 5.0

    def __init__(self, total: float, paid: float, parent=None):
        super().__init__(parent)
        self._total = max(total, 0.01)
        self._paid  = max(paid,  0.0)
        self.setFixedHeight(self._H)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def update_values(self, total: float, paid: float):
        self._total = max(total, 0.01)
        self._paid  = max(paid,  0.0)
        self.update()

    def _state(self) -> str:
        if self._paid <= 0:           return "unpaid"
        if self._paid < self._total:  return "partial"
        return "paid"

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        fill_c, bg_c = _PAY_COLORS[self._state()]
        w, h = float(self.width()), float(self._H)

        # Track
        track = QPainterPath()
        track.addRoundedRect(QRectF(0, 0, w, h), self._R, self._R)
        painter.fillPath(track, QColor(bg_c))

        # Fill
        ratio  = min(self._paid / self._total, 1.0)
        fill_w = max(w * ratio, self._R * 2) if ratio > 0 else 0.0
        if fill_w > 0:
            fill = QPainterPath()
            fill.addRoundedRect(QRectF(0, 0, fill_w, h), self._R, self._R)
            painter.fillPath(fill.intersected(track), QColor(fill_c))

        painter.end()


# ═══════════════════════════════════════════════════════════════════════════
#  PIECE ROW
# ═══════════════════════════════════════════════════════════════════════════

_PIECE_TYPE_ICON = {
    "vest":   ("fa5s.tshirt",      "#1C2C55"),
    "pants":  ("fa5s.grip-lines",  "#16A34A"),
    "jacket": ("fa5s.user-tie",    "#7C3AED"),
    "chemise":("fa5s.tshirt",      "#EA580C"),
    "shoes":  ("fa5s.walking",     "#6C757D"),
}


class _PieceTableHeader(QFrame):
    """Dark navy header row matching inventory_details._TableHeader."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("pieces_table_header")
        self.setFixedHeight(36)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(20, 0, 16, 0)
        lay.setSpacing(0)

        def _col(text: str, stretch: int):
            lbl = QLabel(text)
            lbl.setObjectName("pieces_header_cell")
            lay.addWidget(lbl, stretch)

        _col("ID",         3)
        _col("TYPE",       3)
        _col("SIZE",       2)
        _col("SERIES / NAME", 4)
        _col("CONDITION",  3)


class _PieceRow(QFrame):
    """One piece row: ID | Type (icon+text) | Size | Series name | Condition pill."""

    def __init__(self, piece: dict, parent=None):
        super().__init__(parent)
        self.setObjectName("piece_row")
        self.setFixedHeight(46)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(20, 0, 16, 0)
        lay.setSpacing(0)

        def _cell(widget: QWidget, stretch: int):
            w = QWidget()
            w.setObjectName("piece_cell")
            cl = QHBoxLayout(w)
            cl.setContentsMargins(0, 0, 8, 0)
            cl.setSpacing(0)
            cl.addWidget(widget)
            cl.addStretch()
            lay.addWidget(w, stretch)

        def _text(t: str) -> QLabel:
            lbl = QLabel(str(t) if t else "—")
            lbl.setObjectName("piece_cell_text")
            return lbl

        # ── ID ──────────────────────────────────────────────────────
        id_lbl = QLabel(piece.get("display_id", "—"))
        id_lbl.setObjectName("piece_display_id")
        _cell(id_lbl, 3)

        # ── Type (icon + label) ──────────────────────────────────────
        ptype = piece.get("type", "")
        icon_name, icon_color = _PIECE_TYPE_ICON.get(
            ptype.lower(), ("fa5s.box", "#6C757D")
        )
        type_w = QWidget()
        type_w.setObjectName("piece_cell")
        tl = QHBoxLayout(type_w)
        tl.setContentsMargins(0, 0, 8, 0)
        tl.setSpacing(5)
        ico = QLabel()
        ico.setPixmap(qta.icon(icon_name, color=icon_color).pixmap(13, 13))
        tl.addWidget(ico)
        tl.addWidget(_text(ptype))
        tl.addStretch()
        lay.addWidget(type_w, 3)

        # ── Size ────────────────────────────────────────────────
        _cell(_text(str(piece.get("size", "—"))), 2)

        # ── Series / Name ───────────────────────────────────────
        name = (
            piece.get("serie_name")
            or piece.get("name")
            or "—"
        )
        _cell(_text(name), 4)

        # ── Condition ──────────────────────────────────────────────
        cond_w = QWidget()
        cond_w.setObjectName("piece_cell")
        cl = QHBoxLayout(cond_w)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.addWidget(ConditionBadge(piece.get("condition", "Good")))
        cl.addStretch()
        lay.addWidget(cond_w, 3)


# ═══════════════════════════════════════════════════════════════════════════
#  PAYMENT ROW
# ═══════════════════════════════════════════════════════════════════════════

class _PaymentRow(QFrame):
    """[#789] [12/02/2026] [+2,000 DZD] [Cash] [Advance badge]"""

    def __init__(self, payment: dict, parent=None):
        super().__init__(parent)
        self.setObjectName("payment_row")
        self.setFixedHeight(40)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(6, 0, 6, 0)
        lay.setSpacing(10)

        is_refund = payment.get("amount", 0) < 0

        id_lbl = QLabel(f"#{payment['payment_id']}")
        id_lbl.setObjectName("table_cell_id")
        id_lbl.setFont(QFont("Consolas", 11))
        id_lbl.setFixedWidth(48)
        lay.addWidget(id_lbl)

        date_lbl = _label(payment.get("date", "—"))
        date_lbl.setFixedWidth(86)
        lay.addWidget(date_lbl)

        abs_amt = abs(payment.get("amount", 0))
        amt_txt = f"{'−' if is_refund else '+'}{abs_amt:,.0f} DZD"
        amt_lbl = QLabel(amt_txt)
        amt_lbl.setFont(_font(10, QFont.Weight.DemiBold))
        # Conditional color — runtime branch, cannot be static QSS
        amt_lbl.setStyleSheet(
            f"color: {'#DC3545' if is_refund else '#28A745'}; background: transparent;"
        )
        amt_lbl.setFixedWidth(110)
        lay.addWidget(amt_lbl)

        method_lbl = _label(payment.get("method", ""))
        method_lbl.setFixedWidth(110)
        lay.addWidget(method_lbl)

        type_key = payment.get("type", "").lower()
        badge_map = {
            "advance":   "reserved",
            "remaining": "partial",
            "full":      "paid",
            "refund":    "cancelled",
        }
        lay.addWidget(StatusBadge(badge_map.get(type_key, "pending")))
        lay.addStretch()


# ═══════════════════════════════════════════════════════════════════════════
#  MAIN VIEW
# ═══════════════════════════════════════════════════════════════════════════

class ReservationDetailView(QWidget):
    """
    Full-page reservation detail view.

    Usage:
        view = ReservationDetailView(parent=self)
        view.go_back.connect(self._nav_back)
        view.request_payment.connect(self._open_payment_dialog)
        view.load(reservation_manager.get_detail(rid))
    """

    go_back          = pyqtSignal()
    request_deposit  = pyqtSignal(int)
    request_checkout = pyqtSignal(int)
    request_checkin  = pyqtSignal(int)
    request_edit     = pyqtSignal(int)
    request_cancel   = pyqtSignal(int)
    request_payment  = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("res_detail_page")
        self._data: dict | None = None
        self._build_skeleton()
        self.load(_sample_reservation())   # TODO: replace with manager call

    # ── Skeleton ───────────────────────────────────────────────────────────

    def _build_skeleton(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Fixed header
        self._header = QFrame()
        self._header.setObjectName("res_detail_header")
        self._header.setFixedHeight(70)
        self._header_lay = QHBoxLayout(self._header)
        self._header_lay.setContentsMargins(24, 0, 24, 0)
        self._header_lay.setSpacing(14)
        root.addWidget(self._header)

        # Scrollable body
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self._body_wrap = QWidget()
        self._body_wrap.setObjectName("res_detail_body")
        self._body_lay = QVBoxLayout(self._body_wrap)
        self._body_lay.setContentsMargins(24, 20, 24, 20)
        self._body_lay.setSpacing(16)
        scroll.setWidget(self._body_wrap)
        root.addWidget(scroll, 1)

        # Fixed action bar
        self._action_bar = QFrame()
        self._action_bar.setObjectName("res_detail_action_bar")
        self._action_bar.setFixedHeight(64)
        self._action_bar_lay = QHBoxLayout(self._action_bar)
        self._action_bar_lay.setContentsMargins(24, 0, 24, 0)
        self._action_bar_lay.setSpacing(10)
        root.addWidget(self._action_bar)

    # ── Public API ─────────────────────────────────────────────────────────

    def load(self, data: dict):
        self._data = data
        self._rebuild_header(data)
        self._rebuild_body(data)
        self._rebuild_action_bar(data)

    # ══════════════════════════════════════════════════════════════════════
    #  HEADER
    # ══════════════════════════════════════════════════════════════════════

    def _rebuild_header(self, d: dict):
        _clear_layout(self._header_lay)

        # ← Back
        back = QPushButton("← Back")
        back.setObjectName("res_det_back_btn")
        back.setFont(_font(11, QFont.Weight.Medium))
        back.setFixedHeight(36)
        back.setCursor(Qt.CursorShape.PointingHandCursor)
        back.clicked.connect(self.go_back)
        self._header_lay.addWidget(back)

        # Thin vertical separator
        vline = QFrame()
        vline.setFrameShape(QFrame.Shape.VLine)
        vline.setObjectName("res_det_vline")
        vline.setFixedHeight(28)
        self._header_lay.addWidget(vline)

        # Title
        title_lbl = QLabel(f"Reservation #{d['reservation_id']}")
        title_lbl.setObjectName("view_title")
        title_lbl.setFont(_font(16, QFont.Weight.Bold))
        self._header_lay.addWidget(title_lbl)

        # Status badge — left side, right after title
        self._header_lay.addWidget(
            StatusBadge(d["status_key"].replace("_", " "))
        )

        # LATE badge — left side, right after status
        today = date.today()
        if d["status_key"] == "picked_up" and d["end_date"] < today:
            days_late = (today - d["end_date"]).days
            late_lbl = QLabel(f"⚠  {days_late}d late")
            late_lbl.setObjectName("detail_late_warn")   # already in QSS
            late_lbl.setFont(_font(10, QFont.Weight.Bold))
            self._header_lay.addWidget(late_lbl)

        self._header_lay.addStretch()

        # Action buttons — top right
        rid    = d["reservation_id"]
        status = d["status_key"]

        if status == "unconfirmed":
            dep = Btn("Collect Deposit", "fa5s.hand-holding-usd", "success",  size=36)
            edt = Btn("Edit",            "fa5s.edit",             "secondary", size=36)
            cnl = Btn("Cancel",          "fa5s.ban",              "danger",    outline=True, size=36)
            dep.clicked.connect(lambda: self.request_deposit.emit(rid))
            edt.clicked.connect(lambda: self.request_edit.emit(rid))
            cnl.clicked.connect(lambda: self.request_cancel.emit(rid))
            for b in (dep, edt, cnl):
                self._header_lay.addWidget(b)

        elif status == "confirmed":
            co  = Btn("Check Out", "fa5s.sign-out-alt", "primary",  size=36)
            edt = Btn("Edit",      "fa5s.edit",         "secondary", size=36)
            cnl = Btn("Cancel",    "fa5s.ban",          "danger",    outline=True, size=36)
            co.clicked.connect(lambda: self.request_checkout.emit(rid))
            edt.clicked.connect(lambda: self.request_edit.emit(rid))
            cnl.clicked.connect(lambda: self.request_cancel.emit(rid))
            for b in (co, edt, cnl):
                self._header_lay.addWidget(b)

        elif status == "picked_up":
            ci = Btn("Check In", "fa5s.sign-in-alt", "purple", size=36)
            ci.clicked.connect(lambda: self.request_checkin.emit(rid))
            self._header_lay.addWidget(ci)

    # ══════════════════════════════════════════════════════════════════════
    #  BODY
    # ══════════════════════════════════════════════════════════════════════

    def _rebuild_body(self, d: dict):
        _clear_layout(self._body_lay)

        # Row 1 — Client (left) + Pieces (right)
        row1 = QHBoxLayout()
        row1.setSpacing(16)
        row1.addWidget(self._build_client_card(d["client"]), stretch=1)
        row1.addWidget(self._build_pieces_card(d["pieces"]), stretch=2)
        self._body_lay.addLayout(row1)

        # Row 2 — Dates (left) + Payment (right)
        row2 = QHBoxLayout()
        row2.setSpacing(16)
        row2.addWidget(self._build_dates_card(d),            stretch=1)
        row2.addWidget(self._build_payment_card(d),          stretch=2)
        self._body_lay.addLayout(row2)

        # Payment history (full width)
        if d.get("payments"):
            self._body_lay.addWidget(self._build_payment_history(d["payments"]))

        # Notes (full width, optional)
        if d.get("notes", "").strip():
            self._body_lay.addWidget(self._build_notes_card(d["notes"]))

        self._body_lay.addStretch()

    # ── CLIENT card ─────────────────────────────────────────────────────

    def _build_client_card(self, client: dict) -> QFrame:
        card, lay = _make_card()

        lay.addWidget(_card_title("Client"))
        lay.addSpacing(12)

        name = QLabel(client["full_name"])
        name.setObjectName("res_det_primary")
        name.setFont(_font(13, QFont.Weight.Bold))
        lay.addWidget(name)

        lay.addSpacing(8)
        lay.addWidget(_divider())
        lay.addSpacing(10)

        lay.addLayout(_field_row("Phone", client["phone_display"]))
        if client.get("email"):
            lay.addLayout(_field_row("Email", client["email"]))

        lay.addStretch()
        return card

    # ── PIECES card ─────────────────────────────────────────────────────

    def _build_pieces_card(self, pieces: list[dict]) -> QFrame:
        card, lay = _make_card()
        lay.setContentsMargins(0, 18, 0, 18)
        lay.setSpacing(0)

        # Card title (keep normal padding for the title row)
        title_w = QWidget()
        tl = QHBoxLayout(title_w)
        tl.setContentsMargins(20, 0, 20, 0)
        tl.addWidget(_card_title(f"Pieces ({len(pieces)})"))
        tl.addStretch()
        lay.addWidget(title_w)
        lay.addSpacing(10)

        if not pieces:
            empty = QLabel("No pieces assigned to this reservation.")
            empty.setObjectName("res_det_muted")
            empty.setFont(_font(10))
            empty_w = QWidget()
            el = QHBoxLayout(empty_w)
            el.setContentsMargins(20, 8, 20, 8)
            el.addWidget(empty)
            lay.addWidget(empty_w)
        else:
            lay.addWidget(_PieceTableHeader())
            for piece in pieces:
                lay.addWidget(_PieceRow(piece))

        lay.addStretch()
        return card

    # ── DATES card ──────────────────────────────────────────────────────

    def _build_dates_card(self, d: dict) -> QFrame:
        card, lay = _make_card()

        lay.addWidget(_card_title("Dates"))
        lay.addSpacing(12)

        start = d["start_date"]
        end   = d["end_date"]
        days  = (end - start).days + 1
        fmt   = lambda dt: dt.strftime("%d %b %Y") if hasattr(dt, "strftime") else str(dt)

        lay.addLayout(_field_row("Pickup",   fmt(start)))
        lay.addLayout(_field_row("Return",   fmt(end)))
        lay.addLayout(_field_row("Duration", f"{days} day{'s' if days != 1 else ''}"))

        if d.get("created_at"):
            lay.addLayout(_field_row("Booked", d["created_at"]))

        # Overdue indicator inside dates card
        today = date.today()
        if d["status_key"] == "picked_up" and d["end_date"] < today:
            days_late = (today - d["end_date"]).days
            lay.addSpacing(8)
            late = QLabel(f"⚠  {days_late} day{'s' if days_late != 1 else ''} overdue")
            late.setObjectName("detail_late_warn")
            late.setFont(_font(10, QFont.Weight.Bold))
            lay.addWidget(late)

        lay.addStretch()
        return card

    # ── PAYMENT card ────────────────────────────────────────────────────

    def _build_payment_card(self, d: dict) -> QFrame:
        card, lay = _make_card()

        total     = d.get("total_price", 0.0)
        paid      = d.get("total_paid",  0.0)
        remaining = max(total - paid, 0.0)
        pct       = int(min(paid / max(total, 0.01) * 100, 100))

        # Header + optional Record Payment button
        hdr = QHBoxLayout()
        hdr.addWidget(_card_title("Payment"))
        hdr.addStretch()
        if remaining > 0:
            rec = Btn("Record Payment", "fa5s.dollar-sign", "success", size=30, icon_sz=12)
            rec.clicked.connect(lambda: self.request_payment.emit(d["reservation_id"]))
            hdr.addWidget(rec)
        lay.addLayout(hdr)
        lay.addSpacing(10)

        # Progress bar
        lay.addWidget(_PaymentBar(total, paid))

        # Percentage
        pct_row = QHBoxLayout()
        pct_row.addStretch()
        pct_lbl = QLabel(f"{pct}%")
        pct_lbl.setObjectName("res_det_muted")
        pct_lbl.setFont(_font(9, QFont.Weight.Medium))
        pct_row.addWidget(pct_lbl)
        lay.addLayout(pct_row)

        lay.addSpacing(8)
        lay.addWidget(_divider())
        lay.addSpacing(8)

        # Total
        lay.addLayout(_field_row("Total", f"{total:,.0f} DZD"))

        # Paid + status badge
        paid_row = QHBoxLayout()
        paid_row.setContentsMargins(0, 4, 0, 4)
        paid_row.setSpacing(8)
        pl = _label("Paid")
        pl.setFixedWidth(86)
        paid_row.addWidget(pl)
        paid_row.addWidget(_value(f"{paid:,.0f} DZD"))
        pay_status = "unpaid" if paid <= 0 else ("partial" if paid < total else "paid")
        paid_row.addWidget(StatusBadge(pay_status))
        paid_row.addStretch()
        lay.addLayout(paid_row)

        # Remaining
        if remaining > 0:
            rem_row = QHBoxLayout()
            rem_row.setContentsMargins(0, 4, 0, 4)
            rem_row.setSpacing(8)
            rl = _label("Remaining")
            rl.setFixedWidth(86)
            rem_row.addWidget(rl)
            rem_val = QLabel(f"{remaining:,.0f} DZD")
            rem_val.setObjectName("detail_remaining")   # already in QSS
            rem_val.setFont(_font(10, QFont.Weight.DemiBold))
            rem_row.addWidget(rem_val)
            rem_row.addStretch()
            lay.addLayout(rem_row)

        lay.addStretch()
        return card

    # ── PAYMENT HISTORY card ────────────────────────────────────────────

    def _build_payment_history(self, payments: list[dict]) -> QFrame:
        card, lay = _make_card()
        lay.addWidget(_card_title(f"Payment History ({len(payments)})"))
        lay.addSpacing(10)
        for i, p in enumerate(payments):
            if i > 0:
                lay.addWidget(_divider())
            lay.addWidget(_PaymentRow(p))
        return card

    # ── NOTES card ──────────────────────────────────────────────────────

    def _build_notes_card(self, notes: str) -> QFrame:
        card, lay = _make_card()
        lay.addWidget(_card_title("Notes"))
        lay.addSpacing(8)
        notes_lbl = QLabel(notes)
        notes_lbl.setObjectName("detail_notes_text")   # already in QSS
        notes_lbl.setFont(_font(10))
        notes_lbl.setWordWrap(True)
        lay.addWidget(notes_lbl)
        return card

    # ══════════════════════════════════════════════════════════════════════
    #  ACTION BAR
    # ══════════════════════════════════════════════════════════════════════

    def _rebuild_action_bar(self, d: dict):
        """Action bar is now empty — all buttons live in the header."""
        _clear_layout(self._action_bar_lay)
        self._action_bar.setFixedHeight(0)   # collapse it visually


# ═══════════════════════════════════════════════════════════════════════════
#  UTILITY
# ═══════════════════════════════════════════════════════════════════════════

def _clear_layout(layout):
    while layout.count():
        item = layout.takeAt(0)
        w = item.widget()
        if w:
            w.deleteLater()
        elif item.layout():
            _clear_layout(item.layout())


# ═══════════════════════════════════════════════════════════════════════════
#  SAMPLE DATA  — remove when wired to reservation_manager
# ═══════════════════════════════════════════════════════════════════════════

def _sample_reservation() -> dict:
    today = date.today()
    return {
        "reservation_id": 234,
        "status_key":     "confirmed",
        "start_date":     today + timedelta(days=4),
        "end_date":       today + timedelta(days=7),
        "total_price":    12500.0,
        "total_paid":     7500.0,
        "notes":          "Wedding event – needs early pickup. Client will call ahead.",
        "created_at":     "12/02/2026",
        "client": {
            "client_id":     145,
            "full_name":     "Ahmed Ben Ali",
            "phone_display": "+213 5 55 12 34 56",
            "email":         "ahmed@example.com",
        },
        "pieces": [
            # Costume — série 1
            {"display_id": "s1v48",  "type": "Vest",    "size": 48, "condition": "Good",      "length": None, "serie_name": "Classic Navy S1"},
            {"display_id": "s1p48",  "type": "Pants",   "size": 48, "condition": "Good",      "length": 95,   "serie_name": "Classic Navy S1"},
            {"display_id": "s1j48",  "type": "Jacket",  "size": 48, "condition": "Fair",      "length": None, "serie_name": "Classic Navy S1"},
            # Costume — série 3
            {"display_id": "s3v50",  "type": "Vest",    "size": 50, "condition": "Good",      "length": None, "serie_name": "Royal Burgundy S3"},
            {"display_id": "s3p50",  "type": "Pants",   "size": 50, "condition": "Good",      "length": 98,   "serie_name": "Royal Burgundy S3"},
            {"display_id": "s3j50",  "type": "Jacket",  "size": 50, "condition": "Like New",  "length": None, "serie_name": "Royal Burgundy S3"},
            # Standalone chemise
            {"display_id": "ch-014", "type": "Chemise", "size": "M","condition": "Good",      "length": None, "name": "White Slim Chemise"},
            # Standalone shoes
            {"display_id": "sh-007", "type": "Shoes",   "size": 43, "condition": "Fair",      "length": None, "name": "Black Oxford Shoes"},
        ],
        "payments": [
            {"payment_id": 789, "date": "12/02/2026", "amount": 3000.0,
             "method": "Cash",            "type": "Advance"},
            {"payment_id": 790, "date": "01/03/2026", "amount": 2500.0,
             "method": "Mobile Transfer", "type": "Advance"},
            {"payment_id": 803, "date": "03/03/2026", "amount": 2000.0,
             "method": "Cash",            "type": "Remaining"},
        ],
    }