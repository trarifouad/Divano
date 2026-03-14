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
    QWidget, QVBoxLayout, QHBoxLayout,
    QButtonGroup, QPushButton, QStackedWidget,
)
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QCursor

from ui.widgets.action_buttons import btn_add_client, ClientActions
from ui.widgets.data_table import DataTable, StatsBar
from ui.widgets.status_badge import StatusBadge
from ui.widgets.confirmation_dialog import confirm_delete
from ui.views.clients.client_detail_view import ClientDetailView
from ui.views.api_client import ApiClient


# ── Main View ──────────────────────────────────────────────────────────────


class ClientListView(QWidget):

    def edit_client_from_detail(self, client: dict):
        """Open edit dialog from detail view, show toast, refresh list, and reload detail after save."""
        from ui.views.clients.client_form_dialog import ClientFormDialog
        dlg = ClientFormDialog(parent=self)
        dlg.set_data(client)
        def after_save(data):
            self.refresh()
            self._show_toast("Client updated successfully!", "success")
            # Reload the updated client in the detail view
            client_id = client.get("id")
            if client_id:
                self._api.get(
                    f"/clients/{client_id}",
                    lambda updated: self._detail_view.load_client(updated if isinstance(updated, dict) else updated.get("client", {})),
                    self._on_error,
                )
        dlg.saved.connect(after_save)
        dlg.exec()
    """Client section: internal stack with list page and detail page.

    Page 0 — list with filter tabs and DataTable.
    Page 1 — ClientDetailView (loaded when View is clicked).
    Search is driven externally via filter_by_text() from the TopBar.
    """
    def showEvent(self, event):
        super().showEvent(event)
        self.refresh()


    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("view_content")

        self._all_clients: list[dict] = []   # full list from API — never filtered
        self._active_filter = "all"
        self._search_text = ""
        self._api = ApiClient(self)

        self._build_ui()
        QTimer.singleShot(0, self.refresh)  # fetch data after UI is shown

    # ────────────────────────────────────────────────────────────
    #  UI BUILD
    # ────────────────────────────────────────────────────────────

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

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

    def _build_stats_bar(self) -> QWidget:
        self._stats = StatsBar()
        self._stats.add_stat("total", "#1C2C55", "Total Clients")
        self._stats.add_stat("active", "#28A745", "Active")
        self._stats.add_stat("inactive", "#6C757D", "Inactive")
        return self._stats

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
    #  API CALLS
    # ────────────────────────────────────────────────────────────

    def refresh(self):
        """Fetch fresh data from the API — call after create/edit/delete."""
        self._fetch_clients()
        self._api.get("/clients/stats", self._on_stats_loaded,   self._on_error)

    def _fetch_clients(self):
        """Fetch clients from API with current search and filter params."""
        params = []
        if self._search_text:
            params.append(f"search={self._search_text}")
        if self._active_filter in ("active", "inactive"):
            params.append(f"status={self._active_filter}")
        query = "?" + "&".join(params) if params else ""
        self._api.get(f"/clients/{query}", self._on_clients_loaded, self._on_error)

    def _on_clients_loaded(self, data):
        self._all_clients = data if isinstance(data, list) else data.get("clients", [])
        self._rebuild_table(self._all_clients)

    def _on_stats_loaded(self, data: dict):
        self._stats.set_value("total",    data.get("total_clients",   0))
        self._stats.set_value("active",   data.get("active_clients",  0))
        self._stats.set_value("inactive", data.get("inactive_clients", 0))

    def _on_error(self, msg: str):
        print(f"[ClientListView] API error: {msg}")

    # ────────────────────────────────────────────────────────────
    #  EVENTS
    # ────────────────────────────────────────────────────────────

    def _on_filter_tab(self, key: str):
        self._active_filter = key
        self._fetch_clients()

    def _on_add_client(self):
        from ui.views.clients.client_form_dialog import ClientFormDialog

        dlg = ClientFormDialog(parent=self)
        dlg.saved.connect(lambda data: self._on_client_saved(data, is_edit=False))
        dlg.exec()

    def _on_client_saved(self, data: dict, is_edit: bool = False):
        self.refresh()
        if is_edit:
            self._show_toast("Client updated successfully!", "success")
        else:
            self._show_toast("Client added successfully!", "success")

    def _on_delete_client(self, client_id: int):
        client = next((c for c in self._all_clients if c["id"] == client_id), None)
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

        self._api.delete(
            f"/clients/{client_id}",
            lambda _: (self.refresh(), self._show_toast("Client deleted successfully!", "success")),
            self._on_error,
        )

    def _on_edit_client(self, client_id: int):
        client = next((c for c in self._all_clients if c["id"] == client_id), None)
        if not client:
            return
        from ui.views.clients.client_form_dialog import ClientFormDialog

        dlg = ClientFormDialog(parent=self)
        dlg.set_data(client)
        dlg.saved.connect(lambda data: self._on_client_saved(data, is_edit=True))
        dlg.exec()

    def _show_toast(self, message: str, toast_type: str = "info"):
        mw = self.window()
        if hasattr(mw, "show_toast"):
            mw.show_toast(message, toast_type)

    def _show_list(self):
        self._stack.setCurrentIndex(0)

    def _on_view_client(self, client_id: int):
        # Fetch fresh detail from API instead of using stale local copy
        self._api.get(
            f"/clients/{client_id}",
            lambda data: self._open_detail(data),
            self._on_error,
        )

    def _open_detail(self, client: dict):
        self._detail_view.load_client(client)
        self._detail_view.set_edit_callback(lambda c: self.edit_client_from_detail(c))
        self._stack.setCurrentIndex(1)

    # ────────────────────────────────────────────────────────────
    #  TABLE ROW
    # ────────────────────────────────────────────────────────────

    def _add_client_row(self, client: dict):
        cid = client["id"]

        badge = StatusBadge("active" if client.get("is_active", True) else "inactive")

        actions = ClientActions()
        actions.view.connect(lambda _cid=cid: self._on_view_client(_cid))
        actions.edit.connect(lambda _cid=cid: self._on_edit_client(_cid))
        actions.delete.connect(lambda _cid=cid: self._on_delete_client(_cid))

        last_rental = client.get("last_rental") or "—"

        self._table.add_row([
            (str(cid), 1),
            (client.get("full_name", ""), 3),
            (client.get("phone_display", client.get("phone", "")), 2),
            (str(client.get("total_reservations", 0)), 2),
            (last_rental, 2),
            (badge, 2),
            (actions, 3),
        ])

    def _connect_empty_action(self):
        from ui.widgets.empty_state import EmptyState

        for i in range(self._table._rows_layout.count()):
            item = self._table._rows_layout.itemAt(i)
            widget = item.widget() if item else None
            if isinstance(widget, EmptyState):
                widget.action_clicked.connect(self._on_add_client)
                break

    # ────────────────────────────────────────────────────────────
    #  PUBLIC API  (called by MainWindow / TopBar)
    # ────────────────────────────────────────────────────────────

    def filter_by_text(self, text: str):
        """Called by MainWindow when TopBar search changes."""
        self._search_text = text.strip()
        self._fetch_clients()

    def _rebuild_table(self, clients: list[dict]):
        self._table.clear_rows()

        if not clients:
            self._table.show_empty("search" if self._search_text else "no_clients")
            self._connect_empty_action()
            return

        for client in clients:
            self._add_client_row(client)
