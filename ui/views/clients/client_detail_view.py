"""
client_detail_view.py
---------------------
Full-page client profile: info card (avatar, contact, stats) on the left;
reservation history and payment history tables on the right.
"""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
import qtawesome as qta

from datetime import date

from ui.widgets.action_buttons import Btn, btn_new_reservation, IconBtn
from ui.widgets.data_table import DataTable
from ui.widgets.status_badge import StatusBadge


# ── Sample data (TODO: wire to API — GET /api/v1/clients/{id}) ───────────────
SAMPLE_RESERVATIONS = [
    {
        "id": 101,
        "pickup": "2026-02-10",
        "return_date": "2026-02-13",
        "status": "returned",
        "pieces": "Costume ×2",
        "total": 5000,
        "paid": 5000,
    },
    {
        "id": 112,
        "pickup": "2026-02-18",
        "return_date": "2026-02-20",
        "status": "returned",
        "pieces": "Costume ×1",
        "total": 4000,
        "paid": 4000,
    },
    {
        "id": 127,
        "pickup": "2026-02-25",
        "return_date": "2026-03-01",
        "status": "picked_up",
        "pieces": "Costume ×3",
        "total": 6000,
        "paid": 3000,
    },
    {
        "id": 134,
        "pickup": "2026-03-05",
        "return_date": "2026-03-07",
        "status": "confirmed",
        "pieces": "Costume ×2",
        "total": 5500,
        "paid": 0,
    },
]

SAMPLE_PAYMENTS = [
    {"date": "2026-02-10", "amount": 5000, "method": "Cash", "type": "Full"},
    {"date": "2026-02-18", "amount": 4000, "method": "Cash", "type": "Full"},
    {
        "date": "2026-02-25",
        "amount": 3000,
        "method": "Mobile Transfer",
        "type": "Advance",
    },
]

_STATUS_MAP = {
    "unconfirmed": "Unconfirmed",
    "confirmed": "Confirmed",
    "pickedup": "Picked Up",
    "returned": "Completed",
    "cancelled": "Cancelled",
}


def _fmt_phone(raw: str) -> str:
    p = raw.replace("+213", "")
    if len(p) == 9:
        return f"+213 {p[0]} {p[1:3]} {p[3:5]} {p[5:7]} {p[7:9]}"
    return raw


def _fmt_money(amount: float) -> str:
    return f"{amount:,.0f} DA"


class ClientDetailView(QWidget):
    """Full-page client profile view."""

    go_back = pyqtSignal()
    open_reservation = pyqtSignal(int)  # reservation id
    open_new_reservation = pyqtSignal(int)  # client id

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("view_content")
        self._client: dict = {}
        self._build_ui()

    # ────────────────────────────────────────────────────────────
    #  BUILD
    # ────────────────────────────────────────────────────────────

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_top_bar())

        # Two-column body
        body = QWidget()
        body.setObjectName("view_content")
        body_lay = QHBoxLayout(body)
        body_lay.setContentsMargins(32, 24, 32, 32)
        body_lay.setSpacing(24)

        body_lay.addWidget(self._build_info_card(), stretch=1)

        right = QVBoxLayout()
        right.setSpacing(20)
        right.addWidget(
            self._build_table_section(
                "fa5s.calendar-alt", "Reservation History", self._build_res_table()
            )
        )
        right.addWidget(
            self._build_table_section(
                "fa5s.money-bill-wave", "Payment History", self._build_pay_table()
            )
        )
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

        # Badge container — replaced each time load_client is called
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

        # Avatar + name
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

        # Contact rows
        self._phone_row = self._icon_row("fa5s.phone-alt", "—")
        self._notes_row = self._icon_row("fa5s.sticky-note", "—")
        lay.addWidget(self._phone_row)
        lay.addWidget(self._notes_row)

        lay.addWidget(self._hline())

        # Stat boxes
        stats = QHBoxLayout()
        stats.setSpacing(12)
        self._box_rentals = self._stat_box("Total Rentals", "0", "#1C2C55")
        self._box_spent = self._stat_box("Total Spent", "0 DA", "#28A745")
        self._box_outstanding = self._stat_box("Outstanding", "0 DA", "#DC3545")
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
        """Stat chip with colored accent top border."""
        box = QFrame()
        box.setObjectName("detail_stat_chip")
        # Only override the top border color; everything else from QSS
        box.setStyleSheet(
            f"QFrame#detail_stat_chip {{ border-top: 3px solid {accent}; }}"
        )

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
        """Wrap a DataTable in a card with an icon + title header."""
        card = QFrame()
        card.setObjectName("data_table")

        lay = QVBoxLayout(card)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        # Header row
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

        sep = self._hline()
        lay.addWidget(sep)

        lay.addWidget(table, 1)
        return card

    def _build_res_table(self) -> DataTable:
        self._res_table = DataTable()
        self._res_table.set_header(
            [
                ("ID", 1),
                ("Pieces", 2),
                ("Start", 2),
                ("End", 2),
                ("Status", 2),
                ("Payment", 2),
                ("Actions", 2),
            ]
        )
        return self._res_table

    def _build_pay_table(self) -> DataTable:
        self._pay_table = DataTable()
        self._pay_table.set_header(
            [
                ("Date", 2),
                ("Amount", 2),
                ("Method", 2),
                ("Type", 2),
            ]
        )
        return self._pay_table

    # ────────────────────────────────────────────────────────────
    #  PUBLIC API
    # ────────────────────────────────────────────────────────────

    def load_client(self, client: dict):
        """
        Populate the view with client data.

        Expected keys: id, full_name, phone, notes, is_active,
                       total_reservations, outstanding, created_at
        TODO: wire to API — GET /api/v1/clients/{id}
        """
        self._client = client
        name = client.get("full_name", "—")

        # Top bar
        self._title_lbl.setText(name)
        status = "active" if client.get("is_active", True) else "inactive"
        # Swap badge widget inside container
        while self._badge_ctr_lay.count():
            w = self._badge_ctr_lay.takeAt(0).widget()
            if w:
                w.deleteLater()
        self._badge_ctr_lay.addWidget(StatusBadge(status))

        # Info card
        initials = (
            "".join(w[0].upper() for w in name.split()[:2]) if name != "—" else "?"
        )
        self._avatar_lbl.setText(initials)
        self._card_name.setText(name)

        since = client.get("created_at", "")
        self._card_since.setText(
            f"Member since {since[:10]}" if since else "Member since —"
        )

        self._set_icon_text(
            self._phone_row, _fmt_phone(client.get("phone", "")) or "No phone"
        )
        self._set_icon_text(self._notes_row, client.get("notes", "") or "No notes")

        total_spent = sum(p["amount"] for p in SAMPLE_PAYMENTS)  # TODO: from API
        self._set_stat(self._box_rentals, str(client.get("total_reservations", 0)))
        self._set_stat(self._box_spent, _fmt_money(total_spent))
        self._set_stat(self._box_outstanding, _fmt_money(client.get("outstanding", 0)))

        self._load_reservations()
        self._load_payments()

    # ── Helpers ───────────────────────────────────────────────────

    def _set_icon_text(self, row: QWidget, text: str):
        lbl = row.findChild(QLabel, "_icon_text")
        if lbl:
            lbl.setText(text)

    def _set_stat(self, box: QFrame, value: str):
        lbl = box.findChild(QLabel, "detail_stat_num")
        if lbl:
            lbl.setText(value)

    def _load_reservations(self):
        """TODO: wire to API."""
        self._res_table.clear_rows()
        today = date.today()
        for r in SAMPLE_RESERVATIONS:
            status_key = r["status"].lower().replace(" ", "_")
            status_label = _STATUS_MAP.get(status_key, status_key.title())

            total = r["total"]
            paid = r["paid"]
            if paid <= 0:
                payment_label = "Unpaid"
            elif paid < total:
                payment_label = "Partial"
            else:
                payment_label = "Paid"

            try:
                end_date = date.fromisoformat(r["return_date"])
            except ValueError:
                end_date = today

            is_late = status_key == "picked_up" and end_date < today
            row_tint = "#FEF2F2" if is_late else None

            actions = IconBtn("fa5s.list-alt", "#1F4788", "View Details")
            actions.clicked.connect(
                lambda _=False, rid=r["id"]: self.open_reservation.emit(rid)
            )

            self._res_table.add_row(
                [
                    (f"#{r['id']}", 1),
                    (r["pieces"], 2),
                    (r["pickup"], 2),
                    (r["return_date"], 2),
                    (StatusBadge(status_label), 2),
                    (StatusBadge(payment_label), 2),
                    (actions, 2),
                ],
                tint=row_tint,
            )

    def _load_payments(self):
        """TODO: wire to API."""
        self._pay_table.clear_rows()
        for p in SAMPLE_PAYMENTS:
            self._pay_table.add_row(
                [
                    (p["date"], 2),
                    (_fmt_money(p["amount"]), 2),
                    (p["method"], 2),
                    (p["type"], 2),
                ]
            )

    # ────────────────────────────────────────────────────────────
    #  EVENTS
    # ────────────────────────────────────────────────────────────

    def _on_edit(self):
        if not self._client:
            return
        from ui.views.clients.client_form_dialog import ClientFormDialog

        dlg = ClientFormDialog(parent=self)
        dlg.set_data(self._client)
        dlg.saved.connect(
            lambda data: (self._client.update(data), self.load_client(self._client))
        )
        dlg.exec()

    def _on_new_reservation(self):
        cid = self._client.get("id", 0)
        if cid:
            self.open_new_reservation.emit(cid)
