"""
reservation_list_view.py
========================
Reservation list with real business-logic statuses, context-aware
row actions, and combined status + date-range filters.

STATUS WORKFLOW
───────────────
  New reservation created
    │  total_paid < 2000 DZD  →  unconfirmed   (client may walk away)
    │  total_paid ≥ 2000 DZD  →  confirmed     (deposit secured)
    ▼
  unconfirmed ──[Collect Deposit ≥2000 DZD]──▶ confirmed
  confirmed   ──[Check Out — hand to client]──▶ picked_up
  picked_up   ──[Check In  — client returns]──▶ returned
  unconfirmed / confirmed ──[Cancel]──────────▶ cancelled

  picked_up + end_date < today  →  shown as LATE (red pill in End column)

CONTEXT ACTIONS (only what makes sense per status)
───────────────────────────────────────────────────
  unconfirmed  →  👁 View | 💰 Collect Deposit | ✏ Edit | ✕ Cancel
  confirmed    →  👁 View | ✏ Edit | → Check Out | ✕ Cancel
  picked_up    →  👁 View | ← Check In
  returned     →  👁 View
  cancelled    →  👁 View

DATE FILTERS (overlap logic — reservation active during selected period)
────────────
  All Time · Today · This Week · This Month

All element styles live in style.qss. Zero inline stylesheets here.

─────────────────────────────────────────────────────────────────────────
QSS BLOCKS TO ADD TO style.qss
─────────────────────────────────────────────────────────────────────────
  /* Status tab strip (underline style) */
  QPushButton#res_filter_tab {
      background: transparent; border: none;
      border-bottom: 2px solid transparent;
      padding: 8px 16px; font-size: 10pt; font-weight: 600; color: #6C757D;
  }
  QPushButton#res_filter_tab:checked { color: #1F4788; border-bottom-color: #1F4788; }
  QPushButton#res_filter_tab:hover   { color: #1F4788; }

  /* Date filter pills */
  QPushButton#res_date_btn {
      background: #F0F2F5; border: 1px solid #DEE2E6; border-radius: 6px;
      padding: 5px 12px; font-size: 9pt; font-weight: 600; color: #6C757D;
      margin-left: 4px;
  }
  QPushButton#res_date_btn:checked         { background: #1F4788; border-color: #1F4788; color: #FFF; }
  QPushButton#res_date_btn:hover:!checked  { background: #E2E6EA; }

  /* Calendar button */
  QPushButton#res_calendar_btn {
      background: white; border: 1.5px solid #DEE2E6; border-radius: 8px;
      padding: 0 16px; font-size: 10pt; color: #495057; font-weight: 600;
  }
  QPushButton#res_calendar_btn:hover { border-color: #1F4788; color: #1F4788; }
─────────────────────────────────────────────────────────────────────────
"""

from datetime import date, timedelta

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QButtonGroup, QStackedWidget,
)
from PyQt6.QtCore import Qt, pyqtSignal

from ui.widgets.data_table import DataTable, StatsBar
from ui.widgets.action_buttons import Btn, IconBtn
from ui.widgets.status_badge import StatusBadge
from ui.views.reservations.reservation_detail_view import ReservationDetailView
from ui.views.reservations.reservation_form_view import ReservationFormView
from ui.views.reservations.availability_calendar_view import AvailabilityCalendarView
from utils.api_client import APIClient


# ── Business rule ──────────────────────────────────────────────────────────
DEPOSIT_THRESHOLD = 2000   # DZD — minimum deposit to confirm a reservation


# ═══════════════════════════════════════════════════════════════════════════
#  END DATE CELL — date text + optional LATE pill
# ═══════════════════════════════════════════════════════════════════════════

class _EndDateCell(QWidget):
    """
    Shows the return date.
    Appends a red LATE pill when status is picked_up and end_date < today.
    """

    def __init__(self, end_date: date, status_key: str, parent=None):
        super().__init__(parent)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        lbl = QLabel(end_date.strftime("%d/%m/%Y"))
        lbl.setObjectName("table_cell")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(lbl)

        pass  # late indicator handled via row tint


# ═══════════════════════════════════════════════════════════════════════════
#  MAIN VIEW
# ═══════════════════════════════════════════════════════════════════════════

class ReservationListView(QWidget):
    """
    Signals — connect from MainWindow or parent.

    Navigation:
        open_detail(int)      — View button clicked
        open_new()            — New Reservation button clicked
        open_calendar()       — Availability Calendar button clicked

    Status transitions (wire to reservation_manager):
        request_deposit(int)  — Collect Deposit  → unconfirmed → confirmed
        request_checkout(int) — Check Out        → confirmed   → picked_up
        request_checkin(int)  — Check In         → picked_up   → returned
        request_edit(int)     — Edit form
        request_cancel(int)   — Cancel           → cancelled
    """

    open_detail      = pyqtSignal(int)
    open_new         = pyqtSignal()
    open_calendar    = pyqtSignal()

    _COLUMNS = [
        ("ID",      1), ("Client",  2), ("Pieces",  2),
        ("Start",   2), ("End",     2), ("Status",  2),
        ("Payment", 2), ("Actions", 2),
    ]

    _STATUS_TABS = [
        ("All",         "all"),
        ("Unconfirmed", "unconfirmed"),
        ("Confirmed",   "confirmed"),
        ("Picked Up",   "picked_up"),
        ("Returned",    "returned"),
        ("Cancelled",   "cancelled"),
    ]

    _DATE_FILTERS = [
        ("All Time",   "all"),
        ("Today",      "today"),
        ("This Week",  "week"),
        ("This Month", "month"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("view_content")

        self._all_rows:    list[dict] = []
        self._active_tab:  str = "all"
        self._active_date: str = "all"
        self._search_text: str = ""

        self._build_ui()
        self.open_new.connect(self._show_form)
        self.refresh_data()

    # ══════════════════════════════════════════════════════════════════════
    #  UI CONSTRUCTION
    # ══════════════════════════════════════════════════════════════════════

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Internal stack: 0 = list, 1 = detail
        self._stack = QStackedWidget()
        root.addWidget(self._stack)

        # ── Page 0: List ────────────────────────────────────────
        list_page = QWidget()
        list_page.setObjectName("view_content")
        list_layout = QVBoxLayout(list_page)
        list_layout.setContentsMargins(32, 24, 32, 32)
        list_layout.setSpacing(0)

        list_layout.addLayout(self._build_toolbar())
        list_layout.addSpacing(20)
        list_layout.addWidget(self._build_stats_bar())
        list_layout.addSpacing(20)
        list_layout.addLayout(self._build_filter_row())
        list_layout.addSpacing(20)
        list_layout.addWidget(self._build_table(), stretch=1)
        self._stack.addWidget(list_page)

        # ── Page 1: Detail ──────────────────────────────────────
        self._detail_view = ReservationDetailView()
        self._detail_view.go_back.connect(self._show_list)
        self._detail_view.request_deposit.connect(lambda rid: self._update_status(rid, "confirmed"))
        self._detail_view.request_checkout.connect(lambda rid: self._update_status(rid, "picked_up"))
        self._detail_view.request_checkin.connect(lambda rid: self._update_status(rid, "returned"))
        self._detail_view.request_cancel.connect(lambda rid: self._update_status(rid, "cancelled"))
        self._detail_view.request_payment.connect(self._on_request_payment)
        self._stack.addWidget(self._detail_view)

        # ── Page 2: New Reservation Form ───────────────────────
        self._form_view = ReservationFormView()
        self._form_view.go_back.connect(self._show_list)
        self._form_view.saved.connect(self._save_new_reservation)
        self._stack.addWidget(self._form_view)

        # ── Page 3: Calendar ──────────────────────────────
        self._calendar_view = AvailabilityCalendarView()
        self._calendar_view.go_back.connect(self._show_list)
        self._stack.addWidget(self._calendar_view)

    def _build_toolbar(self) -> QHBoxLayout:
        bar = QHBoxLayout()
        bar.setSpacing(10)
        bar.addStretch()

        self._calendar_btn = QPushButton("📅  Availability Calendar")
        self._calendar_btn.setObjectName("res_calendar_btn")
        self._calendar_btn.setFixedHeight(40)
        self._calendar_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._calendar_btn.clicked.connect(self._show_calendar)
        bar.addWidget(self._calendar_btn)

        self._new_btn = Btn("New Reservation", "fa5s.plus", "primary", size=40)
        self._new_btn.clicked.connect(self._open_new_form)
        bar.addWidget(self._new_btn)
        return bar

    def _build_stats_bar(self) -> StatsBar:
        self._stats = StatsBar()
        self._stats.add_stat("total",       "#1C2C55", "Total",       0)
        self._stats.add_stat("unconfirmed", "#EA580C", "Unconfirmed", 0)
        self._stats.add_stat("confirmed",   "#3B82F6", "Confirmed",   0)
        self._stats.add_stat("picked_up",   "#7C3AED", "Picked Up",   0)
        self._stats.add_stat("late",        "#DC3545", "Late",        0)
        self._stats.add_stat("due_today",   "#15803D", "Due Today",   0)
        return self._stats

    def _build_filter_row(self) -> QHBoxLayout:
        """
        One row:  [status tabs ...]  ←stretch→  [date buttons ...]
        Status tabs use pill style (like other views); date buttons use compact pills.
        """
        row = QHBoxLayout()
        row.setSpacing(6)

        # Status tabs (left side)
        self._tab_group = QButtonGroup(self)
        self._tab_group.setExclusive(True)
        for i, (label, key) in enumerate(self._STATUS_TABS):
            btn = QPushButton(f"  {label}  ")
            btn.setObjectName("res_filter_tab")
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            self._tab_group.addButton(btn, i)
            row.addWidget(btn)
            btn.clicked.connect(
                lambda _=False, k=key: self._set_status_filter(k)
            )
            if i == 0:
                btn.setChecked(True)

        row.addStretch(1)

        # Date filter buttons (right side)
        self._date_group = QButtonGroup(self)
        self._date_group.setExclusive(True)
        for i, (label, key) in enumerate(self._DATE_FILTERS):
            btn = QPushButton(f"  {label}  ")
            btn.setObjectName("res_date_btn")
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            self._date_group.addButton(btn, i)
            row.addWidget(btn)
            btn.clicked.connect(
                lambda _=False, k=key: self._set_date_filter(k)
            )
            if i == 0:
                btn.setChecked(True)

        return row

    def _build_table(self) -> DataTable:
        self._table = DataTable()
        self._table.set_header(self._COLUMNS)
        return self._table

    # ══════════════════════════════════════════════════════════════════════
    #  STACK NAVIGATION (list ↔ detail)
    # ══════════════════════════════════════════════════════════════════════

    def _show_list(self):
        """Return to the list page (page 0)."""
        self._stack.setCurrentIndex(0)

    def _show_form(self):
        """Open the reservation creation form page."""
        self._form_view.reset()
        self._stack.setCurrentWidget(self._form_view)

    def _show_calendar(self):
        """Open the availability calendar page."""
        self._stack.setCurrentWidget(self._calendar_view)

    def _on_view_detail(self, reservation_id: int):
        """Open detail page for the given reservation."""
        # Fetch fresh data from API
        detail_data = APIClient.get(f"/reservations/{reservation_id}")
        if not detail_data:
            return

        self._detail_view.load(detail_data)
        self._stack.setCurrentIndex(1)

    def _update_status(self, rid: int, status: str):
        """Send status update to API."""
        result = APIClient.put(f"/reservations/{rid}/status", {"status": status})
        if result:
            self.refresh_data()
            if self._stack.currentIndex() == 1: # If in detail view, reload it
                self._detail_view.load(result)

    def _on_request_payment(self, rid: int):
        """Open payment dialog and send to API."""
        from ui.views.reservations.payment_dialog import PaymentDialog
        dlg = PaymentDialog(rid, parent=self)
        if dlg.exec():
            data = dlg.get_data()
            result = APIClient.post(f"/reservations/{rid}/payments", data)
            if result:
                self.refresh_data()
                if self._stack.currentIndex() == 1:
                    self._detail_view.load(result)

    def _save_new_reservation(self, payload: dict):
        """Send new reservation to API and update list."""
        
        pieces_payload = []
        for piece in payload["pieces"]:
            pieces_payload.append({
                "piece_type": piece.get("piece_type", ""),
                "size": str(piece.get("size", "")),
                "series_id": piece.get("series_id", 0),
                "price": float(piece.get("price", 0.0))
            })

        api_payload = {
            "client_id": payload["client_id"],
            "client_name": payload["client_name"],
            "client_phone": payload.get("client_phone"),
            "start_date": payload["start_date"].isoformat(),
            "end_date": payload["end_date"].isoformat(),
            "total_price": payload["total_price"],
            "deposit": payload["deposit"],
            "payment_method": payload["payment_method"],
            "notes": payload.get("notes"),
            "client_pants_length": payload.get("desired_pants_length"),
            "pieces": pieces_payload
        }
        
        result = APIClient.post("/reservations/", api_payload)
        if result:
            self.refresh_data()
            self._show_list()
        else:
            print("Failed to save reservation")

    @staticmethod
    def _build_detail_data(row: dict) -> dict:
        """
        Convert a list-row dict into the full detail dict expected
        by ReservationDetailView.load().

        NOTE: This uses the summary data available from the list row.
        When the real backend is wired, replace with a manager call
        that fetches pieces, payments, and client info by reservation_id.
        """
        # Derive payment status label
        total = row["total_price"]
        paid  = row["total_paid"]

        return {
            "reservation_id": row["id"],
            "status_key":     row["status_key"],
            "status_label":   row["status_label"],
            "start_date":     row["start_date"],
            "end_date":       row["end_date"],
            "total_price":    total,
            "total_paid":     paid,
            "notes":          row.get("notes", ""),
            "created_at":     row.get("created_at", "—"),

            "client": row.get("client_detail", {
                "client_id":     0,
                "full_name":     row["client"],
                "phone_display": "—",
                "email":         "",
            }),

            "pieces": row.get("pieces_detail", [
                {"display_id": pid.strip(), "type": "—", "size": 0,
                 "condition": "Good", "length": None}
                for pid in row["pieces"].split(",") if pid.strip()
            ]),

            "payments": row.get("payments_detail", []),
        }

    # ══════════════════════════════════════════════════════════════════════
    #  PUBLIC API
    # ══════════════════════════════════════════════════════════════════════

    def load_rows(self, rows: list[dict]):
        """
        Feed real rows from the reservation manager.
        """
        self._all_rows = rows
        self._apply_filters()

    def refresh_data(self):
        """Fetch real data from the API and reload."""
        response = APIClient.get("/reservations/")
        if response is None:
            return
            
        formatted_rows = []
        for r in response:
            from datetime import datetime, date
            # Ensure start_date and end_date are date objects
            if isinstance(r.get("start_date"), str):
                 r["start_date"] = date.fromisoformat(r["start_date"])
            if isinstance(r.get("end_date"), str):
                 r["end_date"] = date.fromisoformat(r["end_date"])
            formatted_rows.append(r)
            
        self.load_rows(formatted_rows)

    def refresh(self):
        """Re-apply current filters after an external status change."""
        self._apply_filters()

    def filter_by_text(self, text: str):
        """Called by MainWindow when TopBar search changes."""
        self._search_text = text.strip()
        self._apply_filters()

    # ══════════════════════════════════════════════════════════════════════
    #  FILTERING
    # ══════════════════════════════════════════════════════════════════════

    def _set_status_filter(self, key: str):
        self._active_tab = key
        self._apply_filters()

    def _set_date_filter(self, key: str):
        self._active_date = key
        self._apply_filters()

    def _apply_filters(self):
        rows = list(self._all_rows)

        # 1 — Status
        if self._active_tab != "all":
            rows = [r for r in rows if r["status_key"] == self._active_tab]

        # 2 — Date range (overlap: reservation active during the period)
        today = date.today()
        if self._active_date == "today":
            rows = [r for r in rows
                    if r["start_date"] <= today <= r["end_date"]]

        elif self._active_date == "week":
            w_start = today - timedelta(days=today.weekday())   # Monday
            w_end   = w_start + timedelta(days=6)               # Sunday
            rows = [r for r in rows
                    if r["start_date"] <= w_end and r["end_date"] >= w_start]

        elif self._active_date == "month":
            m_start = today.replace(day=1)
            if today.month == 12:
                m_end = today.replace(year=today.year + 1, month=1, day=1) - timedelta(days=1)
            else:
                m_end = today.replace(month=today.month + 1, day=1) - timedelta(days=1)
            rows = [r for r in rows
                    if r["start_date"] <= m_end and r["end_date"] >= m_start]

        # 3 — Text search (from TopBar)
        query = self._search_text.lower()
        if query:
            rows = [r for r in rows if query in r.get("search_blob", "")]

        self._render_rows(rows)
        self._update_stats(rows)

    # ══════════════════════════════════════════════════════════════════════
    #  RENDERING
    # ══════════════════════════════════════════════════════════════════════

    def _render_rows(self, rows: list[dict]):
        self._table.clear_rows()

        if not rows:
            self._table.show_empty("no_reservations")
            return

        for row in rows:
            rid    = row["id"]
            status = row["status_key"]

            # Single details button — all other actions live on the detail page
            details_btn = IconBtn("fa5s.list-alt", "#1F4788", "View Details")
            details_btn.clicked.connect(
                lambda _=False, r=rid: self._on_view_detail(r))

            # End-date cell
            end_cell = _EndDateCell(row["end_date"], status)

            # Red tint for late rows
            today = date.today()
            is_late = status == "picked_up" and row["end_date"] < today
            row_tint = "#FFEAEA" if is_late else None

            self._table.add_row([
                (row["id_text"],                    1),
                (row["client"],                     2),
                (row["pieces"],                     2),
                (row["start_text"],                 2),
                (end_cell,                          2),
                (StatusBadge(row["status_label"]),  2),
                (StatusBadge(row["payment_label"]), 2),
                (details_btn,                       2),
            ], tint=row_tint)

    # ══════════════════════════════════════════════════════════════════════
    #  STATS — always from the currently visible rows
    # ══════════════════════════════════════════════════════════════════════

    def _update_stats(self, rows: list[dict]):
        today       = date.today()
        total       = len(rows)
        unconfirmed = sum(1 for r in rows if r["status_key"] == "unconfirmed")
        confirmed   = sum(1 for r in rows if r["status_key"] == "confirmed")
        picked_up   = sum(1 for r in rows if r["status_key"] == "picked_up")
        late        = sum(1 for r in rows
                         if r["status_key"] == "picked_up" and r["end_date"] < today)
        due_today   = sum(1 for r in rows
                         if r["status_key"] == "picked_up" and r["end_date"] == today)

        self._stats.set_value("total",       total)
        self._stats.set_value("unconfirmed", unconfirmed)
        self._stats.set_value("confirmed",   confirmed)
        self._stats.set_value("picked_up",   picked_up)
        self._stats.set_value("late",        late)
        self._stats.set_value("due_today",   due_today)

        # Chips turn coloured only when there is something to act on
        for key, count, active_c in [
            ("late",        late,        "#DC3545"),
            ("unconfirmed", unconfirmed, "#EA580C"),
            ("due_today",   due_today,   "#15803D"),
        ]:
            chip = self._stats.get_chip(key)
            if chip:
                chip.set_color(active_c if count > 0 else "#ADB5BD")

    # ══════════════════════════════════════════════════════════════════════
    #  ROW FACTORY — single source of truth for the row dict structure
    # ══════════════════════════════════════════════════════════════════════

    @staticmethod
    def make_row(
        reservation_id: int,
        client: str,
        pieces: str,
        start_date: date,
        end_date: date,
        total_price: float,
        total_paid: float,
        force_status: str | None = None,
    ) -> dict:
        """
        Build a row dict from raw reservation data.

        Status derivation:
          force_status  — always used when provided (for picked_up / returned /
                          cancelled that are stored in the DB)
          total_paid < DEPOSIT_THRESHOLD  →  unconfirmed
          total_paid >= DEPOSIT_THRESHOLD →  confirmed

        Payment label:
          total_paid == 0               →  Unpaid
          0 < total_paid < total_price  →  Partial
          total_paid >= total_price     →  Paid
        """
        # ── Derive status ─────────────────────────────────────────────────
        if force_status:
            status_key = force_status.lower().strip()
        elif total_paid < DEPOSIT_THRESHOLD:
            status_key = "unconfirmed"
        else:
            status_key = "confirmed"

        # ── Status badge label ────────────────────────────────────────────
        label_map = {
            "unconfirmed": "Unconfirmed",
            "confirmed":   "Confirmed",
            "picked_up":   "Picked Up",
            "returned":    "Completed",
            "cancelled":   "Cancelled",
        }
        status_label = label_map.get(status_key, status_key.title())

        # ── Payment badge label ───────────────────────────────────────────
        if total_paid <= 0:
            payment_label = "Unpaid"
        elif total_paid < total_price:
            payment_label = "Partial"
        else:
            payment_label = "Paid"

        id_text    = f"#{reservation_id}"
        start_text = start_date.strftime("%d/%m/%Y")
        end_text   = end_date.strftime("%d/%m/%Y")
        search_blob = " ".join([
            id_text, client.lower(), pieces.lower(),
            start_text, end_text, status_label.lower(), payment_label.lower(),
        ])

        return {
            "id":            reservation_id,
            "id_text":       id_text,
            "client":        client,
            "pieces":        pieces,
            "start_date":    start_date,
            "end_date":      end_date,
            "start_text":    start_text,
            "end_text":      end_text,
            "status_key":    status_key,
            "status_label":  status_label,
            "payment_label": payment_label,
            "total_price":   total_price,
            "total_paid":    total_paid,
            "search_blob":   search_blob,
        }

    # ══════════════════════════════════════════════════════════════════════
    #  SAMPLE DATA
    #  Replace _load_sample_data() with a real manager call once the
    #  backend is wired up (see load_rows() docstring above).
    # ══════════════════════════════════════════════════════════════════════

    def _load_sample_data(self):
        today = date.today()
        mk    = ReservationListView.make_row

        rows = [
            # ── Unconfirmed: no deposit ────────────────────────────────────
            mk(1001, "Karim Mansouri",  "s1v46, s1p46",
               today + timedelta(3),  today + timedelta(6),
               total_price=5000, total_paid=0),

            # ── Unconfirmed: deposit 1500 DZD (below 2000 threshold) ──────
            mk(1002, "Fatima Benali",   "s2v48, s2p48, s2j48",
               today + timedelta(1),  today + timedelta(4),
               total_price=7000, total_paid=1500),

            # ── Confirmed: deposit 2500 DZD (≥ 2000) ─────────────────────
            mk(1003, "Youcef Slimane",  "s3v50, s3p50",
               today + timedelta(1),  today + timedelta(3),
               total_price=4000, total_paid=2500),

            # ── Confirmed: fully paid, starts today ───────────────────────
            mk(1004, "Nadia Cherradi",  "s4v52, s4p52, s4j52",
               today,              today + timedelta(3),
               total_price=6000, total_paid=6000),

            # ── Picked Up: active, not late ───────────────────────────────
            mk(1005, "Omar Bensalem",   "s5v46, s5p46",
               today - timedelta(1),  today + timedelta(2),
               total_price=3000, total_paid=3000,
               force_status="picked_up"),

            # ── Picked Up: due TODAY ──────────────────────────────────────
            mk(1006, "Mehdi Zerrouki",  "s6v44, s6p44",
               today - timedelta(3),  today,
               total_price=3500, total_paid=3500,
               force_status="picked_up"),

            # ── Picked Up: LATE 3 days, partially paid ────────────────────
            mk(1007, "Lynda Hamdi",     "s7v54, s7p54",
               today - timedelta(7),  today - timedelta(3),
               total_price=4500, total_paid=2000,
               force_status="picked_up"),

            # ── Picked Up: LATE 1 day ─────────────────────────────────────
            mk(1008, "Hassan Kaddour",  "s8v46",
               today - timedelta(5),  today - timedelta(1),
               total_price=3000, total_paid=3000,
               force_status="picked_up"),

            # ── Returned (completed) ──────────────────────────────────────
            mk(1009, "Samira Tebbani",  "s9v48, s9p48",
               today - timedelta(8),  today - timedelta(5),
               total_price=5000, total_paid=5000,
               force_status="returned"),

            # ── Cancelled ─────────────────────────────────────────────────
            mk(1010, "Bilal Ouali",     "s10v50",
               today + timedelta(4),  today + timedelta(7),
               total_price=3000, total_paid=0,
               force_status="cancelled"),
        ]

        # ── Enrich rows with detail data (replaces future manager call) ───
        _detail_extras = {
            1001: {
                "client_detail": {"client_id": 1, "full_name": "Karim Mansouri",
                                  "phone_display": "+213 5 50 11 22 33", "email": ""},
                "pieces_detail": [
                    {"display_id": "s1v46", "type": "Vest",   "size": 46,
                     "condition": "Good", "serie_name": "Classic Navy S1"},
                    {"display_id": "s1p46", "type": "Pants",  "size": 46,
                     "condition": "Good", "serie_name": "Classic Navy S1"},
                ],
                "payments_detail": [],
            },
            1002: {
                "client_detail": {"client_id": 2, "full_name": "Fatima Benali",
                                  "phone_display": "+213 5 61 44 55 66", "email": "fatima@mail.dz"},
                "pieces_detail": [
                    {"display_id": "s2v48", "type": "Vest",   "size": 48,
                     "condition": "Good",     "serie_name": "Royal Burgundy S2"},
                    {"display_id": "s2p48", "type": "Pants",  "size": 48,
                     "condition": "Good",     "serie_name": "Royal Burgundy S2"},
                    {"display_id": "s2j48", "type": "Jacket", "size": 48,
                     "condition": "Like New", "serie_name": "Royal Burgundy S2"},
                ],
                "payments_detail": [
                    {"payment_id": 801, "date": "01/03/2026", "amount": 1500.0,
                     "method": "Cash", "type": "Advance"},
                ],
            },
            1003: {
                "client_detail": {"client_id": 3, "full_name": "Youcef Slimane",
                                  "phone_display": "+213 5 70 33 22 11", "email": ""},
                "pieces_detail": [
                    {"display_id": "s3v50", "type": "Vest",  "size": 50,
                     "condition": "Good", "serie_name": "Midnight Black S3"},
                    {"display_id": "s3p50", "type": "Pants", "size": 50,
                     "condition": "Fair", "serie_name": "Midnight Black S3"},
                ],
                "payments_detail": [
                    {"payment_id": 802, "date": "02/03/2026", "amount": 2500.0,
                     "method": "Mobile Transfer", "type": "Advance"},
                ],
            },
            1004: {
                "client_detail": {"client_id": 4, "full_name": "Nadia Cherradi",
                                  "phone_display": "+213 5 55 88 77 66", "email": "nadia@example.com"},
                "pieces_detail": [
                    {"display_id": "s4v52", "type": "Vest",   "size": 52,
                     "condition": "Good",     "serie_name": "Emerald Green S4"},
                    {"display_id": "s4p52", "type": "Pants",  "size": 52,
                     "condition": "Good",     "serie_name": "Emerald Green S4"},
                    {"display_id": "s4j52", "type": "Jacket", "size": 52,
                     "condition": "Like New", "serie_name": "Emerald Green S4"},
                ],
                "payments_detail": [
                    {"payment_id": 803, "date": "04/03/2026", "amount": 6000.0,
                     "method": "Cash", "type": "Full"},
                ],
            },
            1005: {
                "client_detail": {"client_id": 5, "full_name": "Omar Bensalem",
                                  "phone_display": "+213 5 99 12 34 56", "email": ""},
                "pieces_detail": [
                    {"display_id": "s5v46", "type": "Vest",  "size": 46,
                     "condition": "Good", "serie_name": "Classic Navy S5"},
                    {"display_id": "s5p46", "type": "Pants", "size": 46,
                     "condition": "Good", "serie_name": "Classic Navy S5"},
                ],
                "payments_detail": [
                    {"payment_id": 804, "date": "03/03/2026", "amount": 3000.0,
                     "method": "Cash", "type": "Full"},
                ],
            },
            1007: {
                "client_detail": {"client_id": 7, "full_name": "Lynda Hamdi",
                                  "phone_display": "+213 5 44 66 88 00", "email": ""},
                "pieces_detail": [
                    {"display_id": "s7v54", "type": "Vest",  "size": 54,
                     "condition": "Good", "serie_name": "Silver Grey S7"},
                    {"display_id": "s7p54", "type": "Pants", "size": 54,
                     "condition": "Fair", "serie_name": "Silver Grey S7"},
                ],
                "payments_detail": [
                    {"payment_id": 805, "date": "25/02/2026", "amount": 2000.0,
                     "method": "Cash", "type": "Advance"},
                ],
            },
        }

        for row in rows:
            extras = _detail_extras.get(row["id"])
            if extras:
                row.update(extras)

        self._all_rows = rows
        self._apply_filters()

    # ── New reservation ──────────────────────────────────────────────────

    def _open_new_form(self):
        """Emit open_new — MainWindow handles navigation to the form view."""
        self.open_new.emit()
