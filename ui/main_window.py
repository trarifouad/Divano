"""
Main application window with TopBar integration
"""
from PyQt6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout,
                              QStackedWidget, QVBoxLayout)
from PyQt6.QtCore import pyqtSignal

from ui.widgets.sidebar import Sidebar
from ui.widgets.top_bar import TopBar
from ui.components.session import Session

# Single source of truth for the top bar height
TOP_BAR_HEIGHT = 64


class MainWindow(QMainWindow):

    # Emitted when user clicks Logout — main.py listens to this
    logout_requested = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setGeometry(100, 100, 1400, 900)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # === SIDEBAR ===
        self.sidebar = Sidebar(self)
        self.sidebar.navigation_changed.connect(self.switch_view)
        self.sidebar.logout_clicked.connect(self._handle_logout)
        main_layout.addWidget(self.sidebar)

        # === CONTENT STACK ===
        self.content_stack = QStackedWidget()
        main_layout.addWidget(self.content_stack, stretch=1)

        # Keep refs to all top bars so we can update them after login
        self._top_bars: list[TopBar] = []

        # Tracks instantiated (view_name -> page QWidget)
        self._loaded_views: dict[str, QWidget] = {}

        # Tracks the raw content widget for each loaded view
        self._content_widgets: dict[str, QWidget] = {}

        # Placeholder pages added to the stack (one per view slot)
        self._placeholder_pages: dict[str, QWidget] = {}

        self._setup_view_registry()

    # ──────────────────────────────────────────────────────────
    # View registry — NO view is instantiated here
    # ──────────────────────────────────────────────────────────

    def _setup_view_registry(self):
        """
        Register all views with their metadata.
        Nothing is imported or constructed yet.
        """
        # (title, search_placeholder, import_path, class_name)
        self._view_registry = {
            "dashboard":       ("Dashboard",       None,                       "ui.views.dashboard.dashboard_view",             "DashboardView"),
            "clients":         ("Clients",         "Search clients...",        "ui.views.clients.client_list_view",             "ClientListView"),
            "inventory":       ("Inventory",       "Search inventory...",      "ui.views.inventory.inventory_view",             "InventoryView"),
            "reservations":    ("Reservations",    "Search reservations...",   "ui.views.reservations.reservation_list_view",   "ReservationListView"),
            "new_reservation": ("New Reservation", None,                       "ui.views.reservations.reservation_form_view",   "ReservationFormView"),
            "finances":        ("Finances",        "Search transactions...",   "ui.views.finances.financial_view",              "FinancialView"),
            "cleaning":        ("Cleaning",        "Search cleaning tasks...", "ui.views.cleaning.cleaning_queue_view",         "CleaningQueueView"),
            "reports":         ("Reports",         "Search reports...",        "ui.views.reports.reports_dashboard",            "ReportsDashboard"),
            "settings":        ("Settings",        None,                       "ui.views.settings.settings_view",               "SettingsView"),
        }

        # Add one placeholder page per view to the stack so the stack isn't empty
        for view_name in self._view_registry:
            placeholder = QWidget()
            self._placeholder_pages[view_name] = placeholder
            self.content_stack.addWidget(placeholder)

        # Show dashboard placeholder initially (will be replaced on first switch)
        self.content_stack.setCurrentWidget(self._placeholder_pages["dashboard"])

    # ──────────────────────────────────────────────────────────
    # Lazy loader
    # ──────────────────────────────────────────────────────────

    def _ensure_view_loaded(self, view_name: str) -> QWidget:
        """
        Load and return the page for view_name.
        If already loaded, returns cached page immediately.
        On first call: imports the module, constructs the view,
        wraps it with a TopBar, and swaps the placeholder.
        """
        if view_name in self._loaded_views:
            return self._loaded_views[view_name]

        title, search_placeholder, module_path, class_name = self._view_registry[view_name]

        # Lazy import — module is loaded only now
        import importlib
        module = importlib.import_module(module_path)
        ViewClass = getattr(module, class_name)

        content_widget = ViewClass()
        self._content_widgets[view_name] = content_widget

        page, top_bar = self._wrap_with_topbar(title, search_placeholder, content_widget)
        self._top_bars.append(top_bar)

        # Apply current session info to the new top bar immediately
        if Session.is_logged_in():
            top_bar.set_user_name(Session.display_name())
            top_bar.set_user_role(Session.role_label())

        # Replace the placeholder in the stack
        placeholder = self._placeholder_pages[view_name]
        idx = self.content_stack.indexOf(placeholder)
        self.content_stack.insertWidget(idx, page)
        self.content_stack.removeWidget(placeholder)
        placeholder.deleteLater()

        self._loaded_views[view_name] = page

        # Wire up view-specific signals
        if view_name == "new_reservation" and hasattr(content_widget, "go_back"):
            content_widget.go_back.connect(lambda: self.switch_view("dashboard"))

        return page

    # ──────────────────────────────────────────────────────────
    # Session
    # ──────────────────────────────────────────────────────────

    def on_session_started(self):
        """
        Called by main.py right after a successful login.
        Updates every already-loaded top bar and hides Settings
        for employees. Triggers initial load of the dashboard.
        """
        name = Session.display_name()
        role = Session.role_label()

        for top_bar in self._top_bars:
            top_bar.set_user_name(name)
            top_bar.set_user_role(role)

        self.sidebar.set_settings_visible(Session.is_owner())

        # Load dashboard now that the user is authenticated
        self.switch_view("dashboard")

    # ──────────────────────────────────────────────────────────
    # Navigation
    # ──────────────────────────────────────────────────────────

    def switch_view(self, view_name: str):
        if view_name not in self._view_registry:
            print(f"⚠️  Unknown view: {view_name}")
            return

        page = self._ensure_view_loaded(view_name)
        self.content_stack.setCurrentWidget(page)
        print(f"🔄 Switched to: {view_name}")

    def go_to_reservation_form(self):
        """Switch to the new reservation form view."""
        self.switch_view("new_reservation")

    # ──────────────────────────────────────────────────────────
    # TopBar factory
    # ──────────────────────────────────────────────────────────

    def _wrap_with_topbar(self, title: str, search_placeholder,
                          content_widget: QWidget) -> tuple[QWidget, TopBar]:
        """Wrap a content widget with a TopBar. Returns (page, top_bar)."""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        top_bar = TopBar(page)
        top_bar.setFixedHeight(TOP_BAR_HEIGHT)
        top_bar.set_title(title)
        top_bar.set_user_name("—")
        top_bar.set_user_role("—")

        if search_placeholder:
            top_bar.set_search_placeholder(search_placeholder)
            top_bar.show_search()
        else:
            top_bar.hide_search()

        top_bar.search_changed.connect(
            lambda text, w=content_widget: self._propagate_search(w, text))
        top_bar.notification_clicked.connect(self.on_notification_clicked)
        top_bar.settings_clicked.connect(self.on_settings_clicked)
        top_bar.profile_clicked.connect(self.on_profile_clicked)

        layout.addWidget(top_bar)
        layout.addWidget(content_widget, stretch=1)

        return page, top_bar

    # ──────────────────────────────────────────────────────────
    # Search propagation
    # ──────────────────────────────────────────────────────────

    def _propagate_search(self, content_widget: QWidget, text: str):
        """Forward search text to the active view if it supports it."""
        if hasattr(content_widget, "filter_by_text"):
            content_widget.filter_by_text(text)

    # ──────────────────────────────────────────────────────────
    # TopBar signal handlers
    # ──────────────────────────────────────────────────────────

    def on_notification_clicked(self):
        print("🔔 Notifications clicked")

    def on_settings_clicked(self):
        self.switch_view("settings")

    def on_profile_clicked(self):
        print("👤 Profile clicked")

    # ──────────────────────────────────────────────────────────
    # Logout
    # ──────────────────────────────────────────────────────────

    def _handle_logout(self):
        """Emit logout_requested — main.py handles Session + screen swap."""
        self.logout_requested.emit()