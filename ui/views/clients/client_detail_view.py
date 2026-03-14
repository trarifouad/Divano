"""
client_detail_view.py
---------------------
Full-page client profile: info card (avatar, contact, stats) on the left;
reservation history and payment history tables on the right.

API: GET /api/clients/{client_id}/history
"""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
import qtawesome as qta

from datetime import date

from ui.widgets.action_buttons import Btn, btn_new_reservation, IconBtn
from ui.widgets.data_table import DataTable
from ui.widgets.status_badge import StatusBadge
from ui.views.api_client import ApiClient


_STATUS_MAP = {
    "unconfirmed": "Unconfirmed",
    "confirmed":   "Confirmed",
    "picked_up":   "Picked Up",
    "pickedup":    "Picked Up",
    "returned":    "Completed",
    "cancelled":   "Cancelled",
}


def _fmt_phone(raw: str) -> str:
    p = raw.replace("+213", "")
    if len(p) == 9:
        return f"+213 {p[0]} {p[1:3]} {p[3:5]} {p[5:7]} {p[7:9]}"
    return raw


def _fmt_money(amount: float) -> str:
    return f"{amount:,.0f} DA"


class ClientDetailView(QWidget):
    def set_edit_callback(self, callback):
        self._edit_callback = callback

    """Full-page client profile view."""

    go_back              = pyqtSignal()
    open_reservation     = pyqtSignal(int)   # reservation id
    open_new_reservation = pyqtSignal(int)   # client id

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("view_content")
        self._client = {}
        self._api = ApiClient(self)
        self._edit_callback = None
        self._build_ui()

    # ────────────────────────────────────────────────────────────
    #  BUILD
    # ────────────────────────────────────────────────────────────

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_top_bar())

        body = QWidget()
        body.setObjectName("view_content")
        body_lay = QHBoxLayout(body)
        body_lay.setContentsMargins(32, 24, 32, 32)
        body_lay.setSpacing(24)

        body_lay.addWidget(self._build_info_card(), stretch=1)

        right = QVBoxLayout()
        right.setSpacing(20)
        right.addWidget(self._build_table_section(
            "fa5s.calendar-alt", "Reservation History", self._build_res_table()))
        right.addWidget(self._build_table_section(
            "fa5s.money-bill-wave", "Payment History", self._build_pay_table()))
        body_lay.addLayout(right, stretch=2)

        root.addWidget(body, 1)

    # ── Top bar ──────────────────────────────────────────────────

    def _build_top_bar(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("detail_top_bar")

        lay = QHBoxLayout(bar)
        lay.setContentsMargins(24, 0, 24, 0)
        lay.setSpacing(12)

        back = Btn("Back", "fa5s.arrow-left", "ghost")
        back.clicked.connect(self.go_back)
        lay.addWidget(back)

        self._title_lbl = QLabel()
        self._title_lbl.setObjectName("view_title")
        lay.addWidget(self._title_lbl)

        self._badge_ctr = QWidget()
        self._badge_ctr_lay = QHBoxLayout(self._badge_ctr)
        self._badge_ctr_lay.setContentsMargins(0, 0, 0, 0)
        self._badge_ctr_lay.setSpacing(0)
        lay.addWidget(self._badge_ctr)

        lay.addStretch()

        edit = Btn("Edit", "fa5s.edit", "secondary", size=36)
        edit.clicked.connect(self._on_edit)
        lay.addWidget(edit)

        res = btn_new_reservation()
        res.clicked.connect(self._on_new_reservation)
        lay.addWidget(res)

        return bar

    # ── Info card ────────────────────────────────────────────────

    def _build_info_card(self) -> QFrame:
        card = QFrame()
        card.setObjectName("stat_card")

        lay = QVBoxLayout(card)
        lay.setContentsMargins(24, 24, 24, 24)
        lay.setSpacing(16)

        top = QHBoxLayout()
        top.setSpacing(16)

        self._avatar_lbl = QLabel()
        self._avatar_lbl.setFixedSize(56, 56)
        self._avatar_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._avatar_lbl.setObjectName("client_avatar")
        top.addWidget(self._avatar_lbl)

        name_col = QVBoxLayout()
        name_col.setSpacing(2)
        self._card_name = QLabel("—")
        self._card_name.setObjectName("view_title")
        name_col.addWidget(self._card_name)

        self._card_since = QLabel("Member since —")
        self._card_since.setObjectName("stat_label")
        name_col.addWidget(self._card_since)

        top.addLayout(name_col, 1)
        lay.addLayout(top)

        lay.addWidget(self._hline())

        self._phone_row = self._icon_row("fa5s.phone-alt", "—")
        self._notes_row = self._icon_row("fa5s.sticky-note", "—")
        lay.addWidget(self._phone_row)
        lay.addWidget(self._notes_row)

        lay.addWidget(self._hline())

        stats = QHBoxLayout()
        stats.setSpacing(12)
        self._box_rentals     = self._stat_box("Total Rentals",  "0",    "#1C2C55")
        self._box_spent       = self._stat_box("Total Spent",    "0 DA", "#28A745")
        self._box_outstanding = self._stat_box("Outstanding",    "0 DA", "#DC3545")
        stats.addWidget(self._box_rentals)
        stats.addWidget(self._box_spent)
        stats.addWidget(self._box_outstanding)
        lay.addLayout(stats)

        lay.addStretch()
        return card

    def _hline(self) -> QFrame:
        d = QFrame()
        d.setObjectName("detail_divider")
        d.setFrameShape(QFrame.Shape.HLine)
        d.setFixedHeight(1)
        return d

    def _icon_row(self, icon_name: str, text: str) -> QWidget:
        w = QWidget()
        row = QHBoxLayout(w)
        row.setContentsMargins(0, 2, 0, 2)
        row.setSpacing(12)

        ic = QLabel()
        ic.setPixmap(qta.icon(icon_name, color="#6C757D").pixmap(16, 16))
        ic.setFixedSize(20, 20)
        row.addWidget(ic)

        lbl = QLabel(text)
        lbl.setObjectName("_icon_text")
        lbl.setFont(QFont("Poppins", 11))
        lbl.setWordWrap(True)
        row.addWidget(lbl, 1)

        return w

    def _stat_box(self, label: str, value: str, accent: str) -> QFrame:
        box = QFrame()
        box.setObjectName("detail_stat_chip")
        box.setStyleSheet(f"QFrame#detail_stat_chip {{ border-top: 3px solid {accent}; }}")

        inner = QVBoxLayout(box)
        inner.setContentsMargins(10, 10, 10, 10)
        inner.setSpacing(2)

        v = QLabel(value)
        v.setObjectName("detail_stat_num")
        v.setAlignment(Qt.AlignmentFlag.AlignCenter)
        v.setStyleSheet(f"color: {accent};")
        inner.addWidget(v)

        l = QLabel(label)
        l.setObjectName("detail_stat_label")
        l.setAlignment(Qt.AlignmentFlag.AlignCenter)
        inner.addWidget(l)

        return box

    # ── Table sections ───────────────────────────────────────────

    def _build_table_section(self, icon: str, title: str, table: DataTable) -> QFrame:
        card = QFrame()
        card.setObjectName("data_table")

        lay = QVBoxLayout(card)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        hdr = QWidget()
        h_lay = QHBoxLayout(hdr)
        h_lay.setContentsMargins(20, 14, 20, 10)
        h_lay.setSpacing(8)

        ic = QLabel()
        ic.setPixmap(qta.icon(icon, color="#1C2C55").pixmap(16, 16))
        ic.setFixedSize(20, 20)
        h_lay.addWidget(ic)

        t = QLabel(title)
        t.setObjectName("section_title")
        h_lay.addWidget(t)
        h_lay.addStretch()
        lay.addWidget(hdr)

        lay.addWidget(self._hline())
        lay.addWidget(table, 1)
        return card

    def _build_res_table(self) -> DataTable:
        self._res_table = DataTable()
        self._res_table.set_header([
            ("ID", 1), ("Pieces", 2), ("Start", 2), ("End", 2),
            ("Status", 2), ("Total", 2), ("Paid", 2),
        ])
        return self._res_table

    def _build_pay_table(self) -> DataTable:
        self._pay_table = DataTable()
        self._pay_table.set_header([
            ("Date", 2), ("Amount", 2), ("Method", 2), ("Type", 2),
        ])
        return self._pay_table

    # ────────────────────────────────────────────────────────────
    #  PUBLIC API
    # ────────────────────────────────────────────────────────────

    def load_client(self, client: dict):
        """Entry point — receives a client dict from the list view,
        then immediately fetches full history from the API."""
        self._client = client
        client_id = client.get("id")
        if client_id:
            self._api.get(
                f"/clients/{client_id}/history",
                self._on_history_loaded,
                self._on_error,
            )
        else:
            self._populate(client, [], [])

    # ────────────────────────────────────────────────────────────
    #  API CALLBACKS
    # ────────────────────────────────────────────────────────────

    def _on_history_loaded(self, data: dict):
        """
        Expected shape:
        {
            "client": { id, full_name, phone, phone_display, notes,
                        is_active, total_reservations, outstanding_balance,
                        last_rental, created_at, updated_at },
            "stats": {},
            "reservations": [
                { id, start_date, end_date, status, total_price,
                  total_paid, remaining_balance, pieces_count, created_at }
            ]
        }
        """
        client       = data.get("client", self._client)
        reservations = data.get("reservations", [])
        stats        = data.get("stats", {})

        # Keep local copy up to date
        self._client = client

        self._populate(client, reservations, stats)

    def _on_error(self, msg: str):
        print(f"[ClientDetailView] API error: {msg}")

    # ────────────────────────────────────────────────────────────
    #  POPULATE
    # ────────────────────────────────────────────────────────────

    def _populate(self, client: dict, reservations: list, stats: dict):
        name = client.get("full_name", "—")

        # ── Top bar ──────────────────────────────────────────
        self._title_lbl.setText(name)
        status = "active" if client.get("is_active", True) else "inactive"
        while self._badge_ctr_lay.count():
            w = self._badge_ctr_lay.takeAt(0).widget()
            if w:
                w.deleteLater()
        self._badge_ctr_lay.addWidget(StatusBadge(status))

        # ── Info card ────────────────────────────────────────
        initials = "".join(w[0].upper() for w in name.split()[:2]) if name != "—" else "?"
        self._avatar_lbl.setText(initials)
        self._card_name.setText(name)

        since = client.get("created_at", "")
        self._card_since.setText(f"Member since {since[:10]}" if since else "Member since —")

        phone_display = client.get("phone_display") or _fmt_phone(client.get("phone", ""))
        self._set_icon_text(self._phone_row, phone_display or "No phone")
        self._set_icon_text(self._notes_row, client.get("notes", "") or "No notes")

        # ── Stat boxes ───────────────────────────────────────
        total_spent = sum(
            r.get("total_paid", 0) for r in reservations
        )
        self._set_stat(self._box_rentals,     str(client.get("total_reservations", 0)))
        self._set_stat(self._box_spent,       _fmt_money(total_spent))
        self._set_stat(self._box_outstanding, _fmt_money(client.get("outstanding_balance", 0)))

        # ── Tables ───────────────────────────────────────────
        self._load_reservations(reservations)
        # Payment history not in this endpoint — clear table for now
        # TODO: wire to GET /api/payments?reservation_id={id} per reservation
        self._pay_table.show_empty("no_payments")

    # ────────────────────────────────────────────────────────────
    #  TABLE BUILDERS
    # ────────────────────────────────────────────────────────────

    def _load_reservations(self, reservations: list):
        self._res_table.clear_rows()

        if not reservations:
            self._res_table.show_empty("no_reservations")
            return

        today = date.today()
        for r in reservations:
            status_key   = r.get("status", "").lower().replace(" ", "_")
            status_label = _STATUS_MAP.get(status_key, status_key.title())

            try:
                end_date = date.fromisoformat(r["end_date"])
            except (ValueError, KeyError):
                end_date = today

            is_late  = status_key == "picked_up" and end_date < today
            row_tint = "#FEF2F2" if is_late else None

            # Payment badge
            total_price = r.get("total_price", 0)
            total_paid  = r.get("total_paid", 0)
            if total_paid <= 0:
                pay_label = "Unpaid"
            elif total_paid < total_price:
                pay_label = "Partial"
            else:
                pay_label = "Paid"

            self._res_table.add_row([
                (f"#{r['id']}",                    1),
                (f"Pieces ×{r.get('pieces_count', 0)}", 2),
                (r.get("start_date", "—"),         2),
                (r.get("end_date", "—"),           2),
                (StatusBadge(status_label),        2),
                (_fmt_money(total_price),          2),
                (StatusBadge(pay_label),           2),
            ], tint=row_tint)

    # ────────────────────────────────────────────────────────────
    #  HELPERS
    # ────────────────────────────────────────────────────────────

    def _set_icon_text(self, row: QWidget, text: str):
        lbl = row.findChild(QLabel, "_icon_text")
        if lbl:
            lbl.setText(text)

    def _set_stat(self, box: QFrame, value: str):
        lbl = box.findChild(QLabel, "detail_stat_num")
        if lbl:
            lbl.setText(value)

    # ────────────────────────────────────────────────────────────
    #  EVENTS
    # ────────────────────────────────────────────────────────────

    def _on_edit(self):
        if not self._client:
            return
        if self._edit_callback:
            self._edit_callback(self._client)
            return
        from ui.views.clients.client_form_dialog import ClientFormDialog
        dlg = ClientFormDialog(parent=self)
        dlg.set_data(self._client)
        dlg.saved.connect(self._on_client_updated)
        dlg.exec()

    def _on_client_updated(self, data: dict):
        client_id = self._client.get("id")
        if not client_id:
            return
        self._api.put(
            f"/clients/{client_id}",
            data,
            lambda _: self.load_client(self._client),  # reload fresh from API
            self._on_error,
        )

    def _on_new_reservation(self):
        cid = self._client.get("id", 0)
        if cid:
            self.open_new_reservation.emit(cid)