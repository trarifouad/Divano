"""
Client List View
================
Browse, search, and manage all clients.

Uses the shared widget library:
  - DataTable / TableRow for the table
  - ClientActions for row action buttons
  - StatusBadge for Active / Inactive pills
  - EmptyState for no-data / no-results states
  - btn_add_client() for the header button
  - confirm_delete() for destructive actions
  - StatsBar / StatChip for the summary strip

Note: Search is handled externally by the TopBar widget.
      Call filter_by_text(text) to push search queries into this view.
"""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QButtonGroup,
    QPushButton,
    QStackedWidget,
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QCursor

from ui.widgets.action_buttons import btn_add_client, ClientActions
from ui.widgets.data_table import DataTable, StatsBar
from ui.widgets.status_badge import StatusBadge
from ui.widgets.confirmation_dialog import confirm_delete
from ui.views.clients.client_detail_view import ClientDetailView

# ── Sample data (TODO: wire to API) ────────────────────────────────────────
SAMPLE_CLIENTS: list[dict] = [
    {
        "id": 1,
        "full_name": "Ahmed Ben Ali",
        "phone": "+213555123456",
        "notes": "VIP client",
        "is_active": True,
        "total_reservations": 7,
        "last_rental": "2026-02-15",
        "outstanding": 2000,
    },
    {
        "id": 2,
        "full_name": "Mohamed Khelifi",
        "phone": "+213661987654",
        "notes": "",
        "is_active": True,
        "total_reservations": 3,
        "last_rental": "2026-01-28",
        "outstanding": 0,
    },
    {
        "id": 3,
        "full_name": "Karim Boudiaf",
        "phone": "+213770456789",
        "notes": "Prefers large sizes",
        "is_active": True,
        "total_reservations": 12,
        "last_rental": "2026-02-20",
        "outstanding": 5000,
    },
    {
        "id": 4,
        "full_name": "Yacine Brahimi",
        "phone": "+213550111222",
        "notes": "",
        "is_active": False,
        "total_reservations": 1,
        "last_rental": "2025-11-05",
        "outstanding": 0,
    },
    {
        "id": 5,
        "full_name": "Sofiane Amrouche",
        "phone": "+213667333444",
        "notes": "Wedding season regular",
        "is_active": True,
        "total_reservations": 9,
        "last_rental": "2026-02-27",
        "outstanding": 3500,
    },
    {
        "id": 6,
        "full_name": "Rachid Medjani",
        "phone": "+213778556677",
        "notes": "",
        "is_active": True,
        "total_reservations": 0,
        "last_rental": "—",
        "outstanding": 0,
    },
]


def _format_phone(raw: str) -> str:
    """Format +213XXXXXXXXX → +213 X XX XX XX XX."""
    p = raw.replace("+213", "")
    if len(p) == 9:
        return f"+213 {p[0]} {p[1:3]} {p[3:5]} {p[5:7]} {p[7:9]}"
    return raw


# ── Main View ──────────────────────────────────────────────────────────────


class ClientListView(QWidget):
    """Client section: internal stack with list page and detail page.

    Page 0 — list with filter tabs and DataTable.
    Page 1 — ClientDetailView (loaded when View is clicked).
    Search is driven externally via filter_by_text() from the TopBar.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("view_content")

        self._clients: list[dict] = list(SAMPLE_CLIENTS)
        self._active_filter = "all"
        self._search_text = ""

        self._build_ui()
        self._apply_filters()

    # ────────────────────────────────────────────────────────────
    #  UI BUILD
    # ────────────────────────────────────────────────────────────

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

        list_layout.addWidget(self._build_header())
        list_layout.addSpacing(20)
        list_layout.addWidget(self._build_stats_bar())
        list_layout.addSpacing(16)
        list_layout.addWidget(self._build_filter_bar())
        list_layout.addSpacing(20)

        self._table = DataTable()
        self._table.set_header(
            [
                ("ID", 1),
                ("Full Name", 3),
                ("Phone", 2),
                ("Reservations", 2),
                ("Last Rental", 2),
                ("Status", 2),
                ("Actions", 3),
            ]
        )
        list_layout.addWidget(self._table, 1)
        self._stack.addWidget(list_page)

        # ── Page 1: Detail ──────────────────────────────────────
        self._detail_view = ClientDetailView()
        self._detail_view.go_back.connect(self._show_list)
        self._stack.addWidget(self._detail_view)

    # ── Header ──

    def _build_header(self) -> QWidget:
        w = QWidget()
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)
        lay.addStretch()

        self._add_btn = btn_add_client()
        self._add_btn.clicked.connect(self._on_add_client)
        lay.addWidget(self._add_btn)
        return w

    # ── Stats Bar ──

    def _build_stats_bar(self) -> QWidget:
        self._stats = StatsBar()
        self._stats.add_stat("total", "#1C2C55", "Total Clients")
        self._stats.add_stat("active", "#28A745", "Active")
        self._stats.add_stat("inactive", "#6C757D", "Inactive")
        return self._stats

    # ── Filter Tabs ──

    def _build_filter_bar(self) -> QWidget:
        w = QWidget()
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        self._tab_group = QButtonGroup(self)
        self._tab_group.setExclusive(True)
        self._tabs: dict[str, QPushButton] = {}

        for key, label in [
            ("all", "All"),
            ("active", "Active"),
            ("inactive", "Inactive"),
        ]:
            btn = QPushButton(f"  {label}  ")
            btn.setCheckable(True)
            btn.setObjectName("res_filter_tab")
            btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            btn.clicked.connect(lambda checked, k=key: self._on_filter_tab(k))
            self._tab_group.addButton(btn)
            self._tabs[key] = btn
            lay.addWidget(btn)

        self._tabs["all"].setChecked(True)
        lay.addStretch()
        return w

    # ────────────────────────────────────────────────────────────
    #  EVENTS
    # ────────────────────────────────────────────────────────────

    def _on_filter_tab(self, key: str):
        self._active_filter = key
        self._apply_filters()

    def _on_add_client(self):
        from ui.views.clients.client_form_dialog import ClientFormDialog

        dlg = ClientFormDialog(parent=self)
        dlg.saved.connect(self._on_client_saved)
        dlg.exec()

    def _on_client_saved(self, data: dict):
        """Handle a newly saved (or edited) client."""
        # TODO: wire to API — POST /api/v1/clients or PUT /api/v1/clients/{id}
        if "id" in data and data["id"]:
            # Edit — update in-place
            for i, c in enumerate(self._clients):
                if c["id"] == data["id"]:
                    self._clients[i].update(data)
                    break
        else:
            # New — auto-assign local ID
            max_id = max((c["id"] for c in self._clients), default=0)
            data["id"] = max_id + 1
            data.setdefault("total_reservations", 0)
            data.setdefault("last_rental", "—")
            data.setdefault("outstanding", 0)
            data.setdefault("is_active", True)
            self._clients.append(data)
        self._apply_filters()

    def _show_list(self):
        self._stack.setCurrentIndex(0)

    def _on_view_client(self, client_id: int):
        client = next((c for c in self._clients if c["id"] == client_id), None)
        if not client:
            return
        self._detail_view.load_client(client)
        self._stack.setCurrentIndex(1)

    def _on_edit_client(self, client_id: int):
        client = next((c for c in self._clients if c["id"] == client_id), None)
        if not client:
            return
        from ui.views.clients.client_form_dialog import ClientFormDialog

        dlg = ClientFormDialog(parent=self)
        dlg.set_data(client)
        dlg.saved.connect(self._on_client_saved)
        dlg.exec()

    def _on_delete_client(self, client_id: int):
        client = next((c for c in self._clients if c["id"] == client_id), None)
        if not client:
            return

        has_reservations = client.get("total_reservations", 0) > 0
        detail = (
            "This client's rental history will be preserved."
            if has_reservations
            else "This action cannot be undone."
        )

        if not confirm_delete(client["full_name"], detail, parent=self):
            return

        # TODO: wire to API — DELETE /api/v1/clients/{id}
        if has_reservations:
            # Soft delete — mark inactive
            client["is_active"] = False
        else:
            self._clients.remove(client)
        self._apply_filters()

    # ────────────────────────────────────────────────────────────
    #  FILTERING + TABLE REFRESH
    # ────────────────────────────────────────────────────────────

    def _apply_filters(self):
        """Rebuild table rows based on active filter + search text."""
        filtered = list(self._clients)

        # Status filter
        if self._active_filter == "active":
            filtered = [c for c in filtered if c.get("is_active", True)]
        elif self._active_filter == "inactive":
            filtered = [c for c in filtered if not c.get("is_active", True)]

        # Text search (name or phone) — driven by TopBar via filter_by_text()
        query = self._search_text.lower()
        if query:
            filtered = [
                c
                for c in filtered
                if query in c["full_name"].lower()
                or query in c.get("phone", "").replace(" ", "")
            ]

        # Update stats
        total = len(self._clients)
        active = sum(1 for c in self._clients if c.get("is_active", True))
        inactive = total - active
        self._stats.set_value("total", total)
        self._stats.set_value("active", active)
        self._stats.set_value("inactive", inactive)

        # Rebuild table
        self._table.clear_rows()

        if not filtered:
            if query:
                self._table.show_empty("search")
            else:
                self._table.show_empty("no_clients")
            self._connect_empty_action()
            return

        for client in filtered:
            self._add_client_row(client)

    def _connect_empty_action(self):
        """Wire the EmptyState 'Add Client' button to the add-client handler."""
        from ui.widgets.empty_state import EmptyState

        for i in range(self._table._rows_layout.count()):
            item = self._table._rows_layout.itemAt(i)
            widget = item.widget() if item else None
            if isinstance(widget, EmptyState):
                widget.action_clicked.connect(self._on_add_client)
                break

    def _add_client_row(self, client: dict):
        """Add a single client row to the DataTable."""
        cid = client["id"]

        # Status badge
        status = "active" if client.get("is_active", True) else "inactive"
        badge = StatusBadge(status)

        # Action buttons
        actions = ClientActions()
        actions.view.connect(lambda _cid=cid: self._on_view_client(_cid))
        actions.edit.connect(lambda _cid=cid: self._on_edit_client(_cid))
        actions.delete.connect(lambda _cid=cid: self._on_delete_client(_cid))

        self._table.add_row(
            [
                (str(cid), 1),
                (client["full_name"], 3),
                (_format_phone(client.get("phone", "")), 2),
                (str(client.get("total_reservations", 0)), 2),
                (client.get("last_rental", "—"), 2),
                (badge, 2),
                (actions, 3),
            ]
        )

    # ────────────────────────────────────────────────────────────
    #  PUBLIC API (called by TopBar search via MainWindow)
    # ────────────────────────────────────────────────────────────

    def filter_by_text(self, text: str):
        """Called by MainWindow when TopBar search changes."""
        self._search_text = text.strip()
        self._apply_filters()

    def refresh(self):
        """Reload data from backend. TODO: wire to API."""
        self._apply_filters()
