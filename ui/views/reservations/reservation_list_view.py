"""
Reservation List View
Browse and manage all reservations.

Uses:
  - DataTable / StatsBar  (ui.widgets.data_table)
  - StatusBadge           (ui.widgets.status_badge)
  - ReservationActions    (ui.widgets.action_buttons)

All element styles live in style.qss → "RESERVATION LIST VIEW" section.
Zero inline stylesheets in this file.
"""

from datetime import date, timedelta

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QButtonGroup,
)
from PyQt6.QtCore import Qt

from ui.widgets.data_table import DataTable, StatsBar
from ui.widgets.action_buttons import ReservationActions
from ui.widgets.status_badge import StatusBadge


# ── Main View ──────────────────────────────────────────────────────────────

class ReservationListView(QWidget):

    _COLUMNS = [
        ("ID",      1), ("Client",  2), ("Pieces",  2),
        ("Start",   2), ("End",     2), ("Status",  2),
        ("Payment", 2), ("Actions", 3),
    ]
    _TAB_FILTERS = [
        ("All", "all"),
        ("Pending", "pending"),
        ("Active", "active"),
        ("Completed", "completed"),
        ("Cancelled", "cancelled"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("view_content")

        self._all_rows: list[dict] = []
        self._active_tab = "all"
        self._search_text = ""

        self._build_ui()
        self._load_reservations()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(16)
        root.addLayout(self._build_toolbar())
        root.addWidget(self._build_stats_bar())
        root.addLayout(self._build_tabs())
        root.addWidget(self._build_table(), stretch=1)
        root.addLayout(self._build_pagination())

    # ── Toolbar ────────────────────────────────────────────────────────────

    def _build_toolbar(self) -> QHBoxLayout:
        bar = QHBoxLayout()
        bar.setSpacing(10)
        bar.addStretch()

        self.calendar_btn = QPushButton("📅  Availability Calendar")
        self.calendar_btn.setObjectName("res_calendar_btn")
        self.calendar_btn.setFixedHeight(40)
        self.calendar_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        bar.addWidget(self.calendar_btn)

        self.new_btn = QPushButton("＋  New Reservation")
        self.new_btn.setObjectName("res_new_btn")
        self.new_btn.setFixedHeight(40)
        self.new_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        bar.addWidget(self.new_btn)

        return bar

    # ── Filter tab strip ───────────────────────────────────────────────────

    def _build_tabs(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(6)
        self._tab_group = QButtonGroup(self)
        self._tab_group.setExclusive(True)

        for i, (label, key) in enumerate(self._TAB_FILTERS):
            btn = QPushButton(label)
            btn.setObjectName("res_filter_tab")
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            self._tab_group.addButton(btn, i)
            row.addWidget(btn)
            btn.clicked.connect(lambda checked=False, k=key: self._set_active_tab(k))
            if i == 0:
                btn.setChecked(True)

        row.addStretch()
        return row

    # ── Stats bar ──────────────────────────────────────────────────────────

    def _build_stats_bar(self) -> StatsBar:
        self.stats_bar = StatsBar()
        self.stats_bar.add_stat("total",   "#1C2C55", "Total",           0)
        self.stats_bar.add_stat("active",  "#1C2C55", "Active",          0)
        self.stats_bar.add_stat("pending", "#D97706", "Pending",         0)
        self.stats_bar.add_stat("pickups", "#15803D", "Today's Pickups", 0)
        self.stats_bar.add_stat("returns", "#6366F1", "Today's Returns", 0)
        self.stats_bar.add_stat("late",    "#DC3545", "Late",            0)
        return self.stats_bar

    # ── Data table ─────────────────────────────────────────────────────────

    def _build_table(self) -> DataTable:
        self.table = DataTable()
        self.table.set_header(self._COLUMNS)
        return self.table

    # ── Pagination ─────────────────────────────────────────────────────────

    def _build_pagination(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(4)
        row.addStretch()

        for text in ["‹", "1", "2", "3", "›"]:
            btn = QPushButton(text)
            btn.setObjectName(
                "res_page_btn_active" if text == "1" else "res_page_btn"
            )
            btn.setFixedSize(36, 36)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            row.addWidget(btn)

        return row

    # ── Public API ─────────────────────────────────────────────────────────

    def filter_by_text(self, text: str):
        self._search_text = (text or "").strip().lower()
        self._apply_filters()

    def update_stats(self, total=0, active=0, pending=0,
                     pickups=0, returns=0, late=0):
        self.stats_bar.set_value("total",   total)
        self.stats_bar.set_value("active",  active)
        self.stats_bar.set_value("pending", pending)
        self.stats_bar.set_value("pickups", pickups)
        self.stats_bar.set_value("returns", returns)
        self.stats_bar.set_value("late",    late)

    def show_empty(self):
        self.table.show_empty("no_reservations")

    # ── Data / filtering ───────────────────────────────────────────────────

    def _load_reservations(self):
        self._all_rows = self._build_static_rows()
        self._apply_filters()

    def _set_active_tab(self, key: str):
        self._active_tab = key
        self._apply_filters()

    def _apply_filters(self):
        rows = self._all_rows

        if self._active_tab != "all":
            rows = [r for r in rows if r["status_key"] == self._active_tab]

        if self._search_text:
            q = self._search_text
            rows = [r for r in rows if q in r["search_blob"]]

        self._render_rows(rows)
        self._update_stats_from_rows(rows)

    def _render_rows(self, rows: list[dict]):
        self.table.clear_rows()

        if not rows:
            self.table.show_empty("no_reservations")
            return

        for row in rows:
            actions = ReservationActions()
            actions.view.connect(lambda rid=row["id"]: self._on_row_action("view", rid))
            actions.edit.connect(lambda rid=row["id"]: self._on_row_action("edit", rid))
            actions.checkin.connect(lambda rid=row["id"]: self._on_row_action("checkin", rid))
            actions.cancel.connect(lambda rid=row["id"]: self._on_row_action("cancel", rid))

            self.table.add_row([
                (row["id_text"], 1),
                (row["client"], 2),
                (row["pieces"], 2),
                (row["start_text"], 2),
                (row["end_text"], 2),
                (StatusBadge(row["status_label"]), 2),
                (StatusBadge(row["payment_label"]), 2),
                (actions, 3),
            ])

    def _update_stats_from_rows(self, rows: list[dict]):
        today = date.today()
        total = len(rows)
        active = sum(1 for r in rows if r["status_key"] == "active")
        pending = sum(1 for r in rows if r["status_key"] == "pending")
        pickups = sum(1 for r in rows if r["start_date"] == today)
        returns = sum(1 for r in rows if r["end_date"] == today)
        late = sum(
            1
            for r in rows
            if r["status_key"] == "active" and r["end_date"] < today
        )
        self.update_stats(total, active, pending, pickups, returns, late)

    def _build_static_rows(self) -> list[dict]:
        today = date.today()
        return [
            self._make_row(1001, "Karim Mansouri", "s1v46, s1p46", today, today + timedelta(days=2), "pending", "unpaid"),
            self._make_row(1002, "Fatima Benali", "s2v48, s2p48", today - timedelta(days=1), today + timedelta(days=1), "active", "partial"),
            self._make_row(1003, "Youcef Slimane", "s3v50, s3p50", today - timedelta(days=4), today - timedelta(days=2), "completed", "paid"),
            self._make_row(1004, "Nadia Cherradi", "s4v52, s4p52", today - timedelta(days=6), today - timedelta(days=1), "active", "unpaid"),
            self._make_row(1005, "Omar Bensalem", "s1g46, s1v46", today + timedelta(days=1), today + timedelta(days=4), "cancelled", "unpaid"),
            self._make_row(1006, "Lynda Hamdi", "s5v54, s5p54", today, today + timedelta(days=3), "active", "paid"),
            self._make_row(1007, "Mehdi Zerrouki", "s6v44, s6p44", today - timedelta(days=2), today + timedelta(days=2), "pending", "partial"),
            self._make_row(1008, "Samira Tebbani", "s7v48, s7p48", today - timedelta(days=3), today - timedelta(days=1), "completed", "paid"),
        ]

    @staticmethod
    def _make_row(
        reservation_id: int,
        client: str,
        pieces: str,
        start_date: date,
        end_date: date,
        status_key: str,
        payment_key: str,
    ) -> dict:
        status_label = status_key.title()
        payment_map = {"paid": "Paid", "partial": "Partial", "unpaid": "Unpaid"}
        payment_label = payment_map.get(payment_key, "Unpaid")
        id_text = f"#{reservation_id}"
        start_text = start_date.strftime("%d/%m/%Y")
        end_text = end_date.strftime("%d/%m/%Y")

        search_blob = " ".join(
            [id_text, client, pieces, start_text, end_text, status_label, payment_label]
        ).lower()

        return {
            "id": reservation_id,
            "id_text": id_text,
            "client": client,
            "pieces": pieces,
            "start_date": start_date,
            "end_date": end_date,
            "start_text": start_text,
            "end_text": end_text,
            "status_key": status_key,
            "status_label": status_label,
            "payment_label": payment_label,
            "search_blob": search_blob,
        }

    @staticmethod
    def _on_row_action(action: str, reservation_id: int):
        print(f"[ReservationListView] action={action} reservation_id={reservation_id}")
