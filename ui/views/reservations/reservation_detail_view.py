"""
reservation_detail_view.py
--------------------------
Full-page detail view for a single reservation.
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


# ===========================================================================
#  DESIGN TOKENS
# ===========================================================================

_NAVY    = "#1C2C55"
_MUTED   = "#6C757D"
_BORDER  = "#EAEDF1"
_BG_PAGE = "#F5F7FA"

def _font(size: int, weight: QFont.Weight = QFont.Weight.Normal) -> QFont:
    return QFont("Poppins", size, weight)


# ===========================================================================
#  PRIVATE HELPERS
# ===========================================================================

def _make_card() -> tuple[QFrame, QVBoxLayout]:
    card = QFrame()
    card.setObjectName("section_frame")
    lay = QVBoxLayout(card)
    lay.setContentsMargins(20, 18, 20, 18)
    lay.setSpacing(0)
    return card, lay


def _card_title(text: str) -> QLabel:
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


# ===========================================================================
#  PAYMENT PROGRESS BAR
# ===========================================================================

_PAY_COLORS = {
    "unpaid":  ("#DC3545", "#FDECEA"),
    "partial": ("#FD7E14", "#FFF3E0"),
    "paid":    ("#28A745", "#E8F5E9"),
}


class _PaymentBar(QWidget):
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
        track = QPainterPath()
        track.addRoundedRect(QRectF(0, 0, w, h), self._R, self._R)
        painter.fillPath(track, QColor(bg_c))
        ratio  = min(self._paid / self._total, 1.0)
        fill_w = max(w * ratio, self._R * 2) if ratio > 0 else 0.0
        if fill_w > 0:
            fill = QPainterPath()
            fill.addRoundedRect(QRectF(0, 0, fill_w, h), self._R, self._R)
            painter.fillPath(fill.intersected(track), QColor(fill_c))
        painter.end()


# ===========================================================================
#  PIECE ROW
# ===========================================================================

_PIECE_TYPE_ICON = {
    "vest":   ("fa5s.tshirt",      "#1C2C55"),
    "pants":  ("fa5s.grip-lines",  "#16A34A"),
    "jacket": ("fa5s.user-tie",    "#7C3AED"),
    "chemise":("fa5s.tshirt",      "#EA580C"),
    "shoes":  ("fa5s.walking",     "#6C757D"),
}


class _PieceTableHeader(QFrame):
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
        id_lbl = QLabel(piece.get("display_id", "—"))
        id_lbl.setObjectName("piece_display_id")
        _cell(id_lbl, 3)
        ptype = piece.get("type", "")
        icon_name, icon_color = _PIECE_TYPE_ICON.get(ptype.lower(), ("fa5s.box", "#6C757D"))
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
        _cell(_text(str(piece.get("size", "—"))), 2)
        name = piece.get("serie_name") or piece.get("name") or "—"
        _cell(_text(name), 4)
        cond_w = QWidget()
        cond_w.setObjectName("piece_cell")
        cl = QHBoxLayout(cond_w)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.addWidget(ConditionBadge(piece.get("condition", "Good")))
        cl.addStretch()
        lay.addWidget(cond_w, 3)


# ===========================================================================
#  PAYMENT ROW
# ===========================================================================

class _PaymentRow(QFrame):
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
        amt_txt = f"{'-' if is_refund else '+'}{abs_amt:,.0f} DZD"
        amt_lbl = QLabel(amt_txt)
        amt_lbl.setFont(_font(10, QFont.Weight.DemiBold))
        amt_lbl.setStyleSheet(f"color: {'#DC3545' if is_refund else '#28A745'}; background: transparent;")
        amt_lbl.setFixedWidth(110)
        lay.addWidget(amt_lbl)
        method_lbl = _label(payment.get("method", ""))
        method_lbl.setFixedWidth(110)
        lay.addWidget(method_lbl)
        type_key = payment.get("type", "").lower()
        badge_map = {"advance": "reserved", "remaining": "partial", "full": "paid", "refund": "cancelled"}
        lay.addWidget(StatusBadge(badge_map.get(type_key, "pending")))
        lay.addStretch()


# ===========================================================================
#  MAIN VIEW
# ===========================================================================

class ReservationDetailView(QWidget):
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

    def _build_skeleton(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        self._header = QFrame()
        self._header.setObjectName("res_detail_header")
        self._header.setFixedHeight(70)
        self._header_lay = QHBoxLayout(self._header)
        self._header_lay.setContentsMargins(24, 0, 24, 0)
        self._header_lay.setSpacing(14)
        root.addWidget(self._header)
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
        self._action_bar = QFrame()
        self._action_bar.setObjectName("res_detail_action_bar")
        self._action_bar.setFixedHeight(0)
        self._action_bar_lay = QHBoxLayout(self._action_bar)
        root.addWidget(self._action_bar)

    def load(self, data: dict):
        self._data = data
        self._rebuild_header(data)
        self._rebuild_body(data)

    def _rebuild_header(self, d: dict):
        _clear_layout(self._header_lay)
        back = QPushButton("< Back")
        back.setObjectName("res_det_back_btn")
        back.setFont(_font(11, QFont.Weight.Medium))
        back.setFixedHeight(36)
        back.setCursor(Qt.CursorShape.PointingHandCursor)
        back.clicked.connect(self.go_back)
        self._header_lay.addWidget(back)
        vline = QFrame()
        vline.setFrameShape(QFrame.Shape.VLine)
        vline.setObjectName("res_det_vline")
        vline.setFixedHeight(28)
        self._header_lay.addWidget(vline)
        
        rid_text = d.get('id_text', f"#{d.get('id', '—')}")
        title_lbl = QLabel(f"Reservation {rid_text}")
        title_lbl.setObjectName("view_title")
        title_lbl.setFont(_font(16, QFont.Weight.Bold))
        self._header_lay.addWidget(title_lbl)
        self._header_lay.addWidget(StatusBadge(d.get("status_label", "—")))
        today = date.today()
        if d.get("status_key") == "picked_up" and d.get("end_date") and d["end_date"] < today:
            days_late = (today - d["end_date"]).days
            late_lbl = QLabel(f"LATE: {days_late}d")
            late_lbl.setObjectName("detail_late_warn")
            late_lbl.setFont(_font(10, QFont.Weight.Bold))
            self._header_lay.addWidget(late_lbl)
        self._header_lay.addStretch()
        rid = d.get("id")
        status = d.get("status_key")
        if status == "unconfirmed":
            dep = Btn("Collect Deposit", "fa5s.hand-holding-usd", "success", size=36)
            edt = Btn("Edit", "fa5s.edit", "secondary", size=36)
            cnl = Btn("Cancel", "fa5s.ban", "danger", outline=True, size=36)
            dep.clicked.connect(lambda: self.request_deposit.emit(rid))
            edt.clicked.connect(lambda: self.request_edit.emit(rid))
            cnl.clicked.connect(lambda: self.request_cancel.emit(rid))
            for b in (dep, edt, cnl): self._header_lay.addWidget(b)
        elif status == "confirmed":
            co = Btn("Check Out", "fa5s.sign-out-alt", "primary", size=36)
            edt = Btn("Edit", "fa5s.edit", "secondary", size=36)
            cnl = Btn("Cancel", "fa5s.ban", "danger", outline=True, size=36)
            co.clicked.connect(lambda: self.request_checkout.emit(rid))
            edt.clicked.connect(lambda: self.request_edit.emit(rid))
            cnl.clicked.connect(lambda: self.request_cancel.emit(rid))
            for b in (co, edt, cnl): self._header_lay.addWidget(b)
        elif status == "picked_up":
            ci = Btn("Check In (Returned)", "fa5s.sign-in-alt", "purple", size=36)
            ci.clicked.connect(lambda: self.request_checkin.emit(rid))
            self._header_lay.addWidget(ci)
        elif status == "returned":
            comp = Btn("Complete", "fa5s.check-circle", "success", size=36)
            comp.clicked.connect(lambda: self.request_checkout.emit(rid)) 
            self._header_lay.addWidget(comp)

    def _rebuild_body(self, d: dict):
        _clear_layout(self._body_lay)
        row1 = QHBoxLayout(); row1.setSpacing(16)
        row1.addWidget(self._build_client_card(d.get("client_detail", {})), stretch=1)
        row1.addWidget(self._build_pieces_card(d.get("pieces_detail", [])), stretch=2)
        self._body_lay.addLayout(row1)
        row2 = QHBoxLayout(); row2.setSpacing(16)
        row2.addWidget(self._build_dates_card(d), stretch=1)
        row2.addWidget(self._build_payment_card(d), stretch=2)
        self._body_lay.addLayout(row2)
        if d.get("payments_detail"): self._body_lay.addWidget(self._build_payment_history(d["payments_detail"]))
        if d.get("notes", "").strip(): self._body_lay.addWidget(self._build_notes_card(d["notes"]))
        self._body_lay.addStretch()

    def _build_client_card(self, c: dict) -> QFrame:
        card, lay = _make_card()
        lay.addWidget(_card_title("Client"))
        lay.addSpacing(12)
        name = QLabel(c.get("full_name", "—"))
        name.setObjectName("res_det_primary"); name.setFont(_font(13, QFont.Weight.Bold))
        lay.addWidget(name)
        lay.addSpacing(8); lay.addWidget(_divider()); lay.addSpacing(10)
        lay.addLayout(_field_row("Phone", c.get("phone_display", "—")))
        if c.get("email"): lay.addLayout(_field_row("Email", c["email"]))
        lay.addStretch()
        return card

    def _build_pieces_card(self, p: list) -> QFrame:
        card, lay = _make_card(); lay.setContentsMargins(0, 18, 0, 18); lay.setSpacing(0)
        title_w = QWidget(); tl = QHBoxLayout(title_w); tl.setContentsMargins(20, 0, 20, 0)
        tl.addWidget(_card_title(f"Pieces ({len(p)})")); tl.addStretch(); lay.addWidget(title_w); lay.addSpacing(10)
        if not p:
            empty = QLabel("No pieces assigned."); empty.setObjectName("res_det_muted"); empty.setFont(_font(10))
            empty_w = QWidget(); el = QHBoxLayout(empty_w); el.setContentsMargins(20, 8, 20, 8); el.addWidget(empty); lay.addWidget(empty_w)
        else:
            lay.addWidget(_PieceTableHeader())
            for px in p: lay.addWidget(_PieceRow(px))
        lay.addStretch()
        return card

    def _build_dates_card(self, d: dict) -> QFrame:
        card, lay = _make_card(); lay.addWidget(_card_title("Dates")); lay.addSpacing(12)
        start = d.get("start_date"); end = d.get("end_date")
        days = (end - start).days + 1 if (start and end and hasattr(end, 'days')) else 0
        fmt = lambda dt: dt.strftime("%d %b %Y") if hasattr(dt, "strftime") else str(dt)
        lay.addLayout(_field_row("Pickup", fmt(start)))
        lay.addLayout(_field_row("Return", fmt(end)))
        lay.addLayout(_field_row("Duration", f"{days} day(s)"))
        if d.get("created_at"): lay.addLayout(_field_row("Booked", d["created_at"]))
        today = date.today()
        if d.get("status_key") == "picked_up" and d.get("end_date") and d["end_date"] < today:
            days_late = (today - d["end_date"]).days
            lay.addSpacing(8); late = QLabel(f"LATE: {days_late} day(s) overdue")
            late.setObjectName("detail_late_warn"); late.setFont(_font(10, QFont.Weight.Bold)); lay.addWidget(late)
        lay.addStretch()
        return card

    def _build_payment_card(self, d: dict) -> QFrame:
        card, lay = _make_card(); total = float(d.get("total_price", 0.0)); paid = float(d.get("total_paid", 0.0))
        remaining = max(total - paid, 0.0)
        pct = int(min(paid / max(total, 0.01) * 100, 100))
        hdr = QHBoxLayout(); hdr.addWidget(_card_title("Payment")); hdr.addStretch()
        if remaining > 0:
            rec = Btn("Record Payment", "fa5s.dollar-sign", "success", size=30, icon_sz=12)
            rec.clicked.connect(lambda: self.request_payment.emit(d.get("id", 0)))
            hdr.addWidget(rec)
        lay.addLayout(hdr); lay.addSpacing(10); lay.addWidget(_PaymentBar(total, paid))
        pct_row = QHBoxLayout(); pct_row.addStretch(); pct_lbl = QLabel(f"{pct}%")
        pct_lbl.setObjectName("res_det_muted"); pct_lbl.setFont(_font(9, QFont.Weight.Medium)); pct_row.addWidget(pct_lbl); lay.addLayout(pct_row)
        lay.addSpacing(8); lay.addWidget(_divider()); lay.addSpacing(8)
        lay.addLayout(_field_row("Total", f"{total:,.0f} DZD"))
        paid_row = QHBoxLayout(); paid_row.setContentsMargins(0, 4, 0, 4); paid_row.setSpacing(8)
        paid_row.addWidget(_label("Paid")); paid_row.addWidget(_value(f"{paid:,.0f} DZD"))
        pay_status = "unpaid" if paid <= 0 else ("partial" if paid < total else "paid")
        paid_row.addWidget(StatusBadge(pay_status)); paid_row.addStretch(); lay.addLayout(paid_row)
        if remaining > 0:
            rem_row = QHBoxLayout(); rem_row.setContentsMargins(0, 4, 0, 4); rem_row.setSpacing(8)
            rem_row.addWidget(_label("Remaining"))
            rv = QLabel(f"{remaining:,.0f} DZD"); rv.setObjectName("detail_remaining"); rv.setFont(_font(10, QFont.Weight.DemiBold)); rem_row.addWidget(rv); rem_row.addStretch(); lay.addLayout(rem_row)
        lay.addStretch()
        return card

    def _build_payment_history(self, p: list) -> QFrame:
        card, lay = _make_card(); lay.addWidget(_card_title(f"Payment History ({len(p)})")); lay.addSpacing(10)
        for i, px in enumerate(p):
            if i > 0: lay.addWidget(_divider())
            lay.addWidget(_PaymentRow(px))
        return card

    def _build_notes_card(self, n: str) -> QFrame:
        card, lay = _make_card(); lay.addWidget(_card_title("Notes")); lay.addSpacing(8)
        nl = QLabel(n); nl.setWordWrap(True); nl.setFont(_font(10)); lay.addWidget(nl)
        return card

def _clear_layout(lay):
    while lay.count():
        item = lay.takeAt(0)
        if item.widget(): item.widget().deleteLater()
        elif item.layout(): _clear_layout(item.layout())
