"""
Dashboard View
==============
Main landing page — overview of today's activity.

Layout (top → bottom):
  1. Date header
  2. Four StatCards (Pickups · Returns · Cleaning · Revenue)
  3. Quick-action buttons
  4. Two-column bottom: Today's Reservations table  +  Alerts panel

All data is local sample data for now.
Each section that will call the API is marked with  # TODO: wire to API

Auto-refreshes every 60 seconds via QTimer.
"""

from datetime import date, timedelta

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
    QScrollArea,
    QSizePolicy,
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont

from ui.views.dashboard.stat_card import StatCard
from ui.widgets.data_table import DataTable
from ui.widgets.action_buttons import Btn
from ui.widgets.status_badge import StatusBadge


# ── Sample data (replace with API calls) ──────────────────────────────────

_TODAY = date.today()

_SAMPLE_RESERVATIONS = [
    {
        "id": "R-041",
        "client": "Ahmed Ben Ali",
        "pickup": _TODAY,
        "return_": _TODAY + timedelta(days=3),
        "status": "Confirmed",
        "payment": "Paid",
    },
    {
        "id": "R-039",
        "client": "Youssef Khelifi",
        "pickup": _TODAY,
        "return_": _TODAY + timedelta(days=2),
        "status": "Confirmed",
        "payment": "Partial",
    },
    {
        "id": "R-037",
        "client": "Mohamed Saidi",
        "pickup": _TODAY - timedelta(days=1),
        "return_": _TODAY,
        "status": "PickedUp",
        "payment": "Paid",
    },
    {
        "id": "R-035",
        "client": "Karim Bouzid",
        "pickup": _TODAY - timedelta(days=2),
        "return_": _TODAY,
        "status": "PickedUp",
        "payment": "Unpaid",
    },
]

_SAMPLE_ALERTS: list[dict] = [
    {
        "type": "late",
        "client": "Omar Benali",
        "detail": "2 days overdue",
        "res_id": "R-028",
    },
    {
        "type": "late",
        "client": "Samir Hadj",
        "detail": "1 day overdue",
        "res_id": "R-031",
    },
    {
        "type": "payment",
        "client": "Karim Bouzid",
        "detail": "5,000 DZD outstanding",
        "res_id": "R-035",
    },
    {
        "type": "payment",
        "client": "Rafik Amrani",
        "detail": "3,500 DZD outstanding",
        "res_id": "R-033",
    },
]


class DashboardView(QWidget):
    """Main dashboard — first screen the user sees after login."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("view_content")
        self._build_ui()
        self._populate()

        # Connect dashboard quick-action buttons
        self._btn_add_client.clicked.connect(self._on_add_client)
        self._btn_new_res.clicked.connect(self._on_new_reservation)

        # Auto-refresh every 60 s
        self._timer = QTimer(self)
        self._timer.timeout.connect(self.refresh)
        self._timer.start(60_000)
    def _on_add_client(self):
        from ui.views.clients.client_form_dialog import ClientFormDialog
        def refresher():
            self.refresh()
        dlg = ClientFormDialog(parent=self, refresher=refresher)
        dlg.exec()

    def _on_new_reservation(self):
        # Get the main window and switch to reservation form view
        main_window = self.window()
        if hasattr(main_window, 'go_to_reservation_form'):
            main_window.go_to_reservation_form()

    # ══════════════════════════════════════════════════════════
    #  BUILD UI
    # ══════════════════════════════════════════════════════════

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(20)

        # ── Date label ─────────────────────────────────────────
        self._date_lbl = QLabel()
        self._date_lbl.setObjectName("dash_date")
        self._date_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        root.addWidget(self._date_lbl)

        # ── Stat cards ─────────────────────────────────────────
        cards_row = QHBoxLayout()
        cards_row.setSpacing(16)

        self._card_pickups = StatCard("Pickups Today", "#1F4788", "fa5s.arrow-up")
        self._card_returns = StatCard("Returns Due Today", "#F57C00", "fa5s.arrow-down")
        self._card_cleaning = StatCard("Items in Cleaning", "#9C27B0", "fa5s.broom")
        self._card_revenue = StatCard("Month Revenue (DZD)", "#28A745", "fa5s.coins")

        for card in (
            self._card_pickups,
            self._card_returns,
            self._card_cleaning,
            self._card_revenue,
        ):
            cards_row.addWidget(card)

        root.addLayout(cards_row)

        # ── Quick actions ──────────────────────────────────────
        actions_row = QHBoxLayout()
        actions_row.setSpacing(12)

        self._btn_new_res = Btn(
            "New Reservation", "fa5s.calendar-plus", "primary", size=42
        )
        self._btn_add_client = Btn("Add Client", "fa5s.user-plus", "primary", size=42)
        self._btn_checkin = Btn(
            "Check In / Out", "fa5s.exchange-alt", "secondary", size=42
        )

        for btn in (self._btn_new_res, self._btn_add_client, self._btn_checkin):
            btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            actions_row.addWidget(btn)
        actions_row.addStretch()

        root.addLayout(actions_row)

        # ── Bottom: Table + Alerts ─────────────────────────────
        bottom = QHBoxLayout()
        bottom.setSpacing(16)

        # Left: Today's reservations
        left_col = QVBoxLayout()
        left_col.setSpacing(8)
        left_title = QLabel("Today's Reservations")
        left_title.setObjectName("dash_section_title")
        left_col.addWidget(left_title)

        self._table = DataTable()
        self._table.set_header(
            [
                ("ID", 1),
                ("Client", 2),
                ("Pickup", 2),
                ("Return", 2),
                ("Status", 2),
                ("Payment", 2),
            ]
        )
        left_col.addWidget(self._table, stretch=1)
        bottom.addLayout(left_col, stretch=3)

        # Right: Alerts
        right_col = QVBoxLayout()
        right_col.setSpacing(8)
        right_title = QLabel("Alerts")
        right_title.setObjectName("dash_section_title")
        right_col.addWidget(right_title)

        self._alerts_scroll = QScrollArea()
        self._alerts_scroll.setWidgetResizable(True)
        self._alerts_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._alerts_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self._alerts_container = QWidget()
        self._alerts_container.setObjectName("dash_alerts_container")
        self._alerts_layout = QVBoxLayout(self._alerts_container)
        self._alerts_layout.setContentsMargins(0, 0, 0, 0)
        self._alerts_layout.setSpacing(8)
        self._alerts_layout.addStretch()

        self._alerts_scroll.setWidget(self._alerts_container)
        right_col.addWidget(self._alerts_scroll, stretch=1)
        bottom.addLayout(right_col, stretch=2)

        root.addLayout(bottom, stretch=1)

    # ══════════════════════════════════════════════════════════
    #  POPULATE / REFRESH
    # ══════════════════════════════════════════════════════════

    def _populate(self):
        """Fill dashboard with current data."""
        self._date_lbl.setText(_TODAY.strftime("%A, %d %B %Y"))

        # Stat cards  # TODO: wire to API
        self._card_pickups.set_value(
            sum(
                1
                for r in _SAMPLE_RESERVATIONS
                if r["pickup"] == _TODAY and r["status"] == "Confirmed"
            )
        )
        self._card_returns.set_value(
            sum(
                1
                for r in _SAMPLE_RESERVATIONS
                if r["return_"] == _TODAY and r["status"] == "PickedUp"
            )
        )
        self._card_cleaning.set_value(7)  # TODO: GET /api/v1/cleaning/queue
        self._card_revenue.set_value("45,000")  # TODO: GET /api/v1/payments

        self._fill_table()
        self._fill_alerts()

    def _fill_table(self):
        """Populate the Today's Reservations table."""
        self._table.clear_rows()
        # TODO: wire to API — GET /api/v1/reservations?date_from=today&date_to=today
        for r in _SAMPLE_RESERVATIONS:
            status_badge = StatusBadge(r["status"].lower())
            payment_badge = StatusBadge(r["payment"].lower())
            self._table.add_row(
                [
                    (r["id"], 1),
                    (r["client"], 2),
                    (r["pickup"].strftime("%d %b"), 2),
                    (r["return_"].strftime("%d %b"), 2),
                    (status_badge, 2),
                    (payment_badge, 2),
                ]
            )
        if not _SAMPLE_RESERVATIONS:
            self._table.show_empty("no_reservations")

    def _fill_alerts(self):
        """Populate the Alerts panel."""
        # Clear previous alerts (keep trailing stretch)
        while self._alerts_layout.count() > 1:
            item = self._alerts_layout.takeAt(0)
            w = item.widget() if item else None
            if w:
                w.deleteLater()

        if not _SAMPLE_ALERTS:
            self._show_all_clear()
            return

        # TODO: wire to API
        for alert in _SAMPLE_ALERTS:
            card = self._alert_card(alert)
            self._alerts_layout.insertWidget(self._alerts_layout.count() - 1, card)

    # ── Alert card builder ─────────────────────────────────────

    def _alert_card(self, alert: dict) -> QFrame:
        is_late = alert["type"] == "late"
        accent = "#DC3545" if is_late else "#F57C00"

        card = QFrame()
        card.setObjectName("dash_alert_card")

        lay = QVBoxLayout(card)
        lay.setContentsMargins(14, 10, 14, 10)
        lay.setSpacing(4)

        # Top row: icon + title
        top = QHBoxLayout()
        top.setSpacing(8)

        icon_lbl = QLabel("⏰" if is_late else "💰")
        icon_lbl.setFixedWidth(20)
        top.addWidget(icon_lbl)

        title = QLabel("Late Return" if is_late else "Overdue Payment")
        title.setObjectName("dash_alert_title")
        title.setStyleSheet(f"color: {accent}; background: transparent;")
        title.setFont(QFont("Poppins", 12, QFont.Weight.Bold))
        top.addWidget(title)
        top.addStretch()
        lay.addLayout(top)

        client_lbl = QLabel(alert["client"])
        client_lbl.setObjectName("dash_alert_client")
        lay.addWidget(client_lbl)

        detail_lbl = QLabel(alert["detail"])
        detail_lbl.setObjectName("dash_alert_detail")
        lay.addWidget(detail_lbl)

        btn = Btn("View", "fa5s.eye", "ghost", size=28, icon_sz=12)
        lay.addWidget(btn, alignment=Qt.AlignmentFlag.AlignRight)

        return card

    def _show_all_clear(self):
        lbl = QLabel("✅  All clear — no alerts right now.")
        lbl.setObjectName("dash_all_clear")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._alerts_layout.insertWidget(self._alerts_layout.count() - 1, lbl)

    # ══════════════════════════════════════════════════════════
    #  PUBLIC API
    # ══════════════════════════════════════════════════════════

    def refresh(self):
        """Re-fetch and update all dashboard data (called by QTimer)."""
        self._populate()

    def filter_by_text(self, text: str):
        """Forwarded from TopBar search — not used on dashboard."""
        pass
