"""
Main application window with TopBar integration
"""
from PyQt6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout,
                              QStackedWidget, QVBoxLayout)
from PyQt6.QtCore import QPoint, pyqtSignal

from ui.widgets.sidebar import Sidebar
from ui.widgets.top_bar import TopBar
from ui.components.session import Session
# === VIEW IMPORTS ===
from ui.views.dashboard.dashboard_view import DashboardView
from ui.views.clients.client_list_view import ClientListView
from ui.views.inventory.inventory_view import InventoryView
from ui.views.reservations.reservation_list_view import ReservationListView
from ui.views.reservations.reservation_form_view import ReservationFormView
from ui.views.cleaning.cleaning_queue_view import CleaningQueueView
from ui.views.finances.financial_view import FinancialView
from ui.views.reports.reports_dashboard import ReportsDashboard
from ui.views.settings.settings_view import SettingsView
from ui.views.attendance.attendance_view import AttendanceView
from ui.widgets.toast import ToastAlert


# Single source of truth for the top bar height
TOP_BAR_HEIGHT = 64


class MainWindow(QMainWindow):

    # Emitted when user clicks Logout — main.py listens to this
    logout_requested = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.showMaximized()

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
        
        # Keep track of active toasts for stacking
        self._active_toasts: list[ToastAlert] = []

        self.setup_views()


    # ──────────────────────────────────────────────────────────
    # Session
    # ──────────────────────────────────────────────────────────

    def on_session_started(self):
        """
        Called by main.py right after a successful login.
        Updates every top bar with the real user name/role,
        and hides Settings in the sidebar for employees.
        """
        name = Session.display_name()
        role = Session.role_label()

        for top_bar in self._top_bars:
            top_bar.set_user_name(name)
            top_bar.set_user_role(role)

        # Employees cannot access Settings
        self.sidebar.set_settings_visible(Session.is_owner())

        # Show welcome toast
        self.show_toast(f"Welcome back, {name}!", "success")


    # ──────────────────────────────────────────────────────────
    # View setup
    # ──────────────────────────────────────────────────────────

    def setup_views(self):
        """Initialize all views and register them in the stack."""
        self.views = {}

        view_configs = {
            "dashboard":    ("Dashboard",    None,                       DashboardView),
            "clients":      ("Clients",      "Search clients...",        ClientListView),
            "inventory":    ("Inventory",    "Search inventory...",      InventoryView),
            "reservations": ("Reservations", "Search reservations...",   ReservationListView),
            "new_reservation": ("New Reservation", None,                 ReservationFormView),
            "finances":     ("Finances",     "Search transactions...",   FinancialView),
            "cleaning":     ("Cleaning",     "Search cleaning tasks...", CleaningQueueView),
            "reports":      ("Reports",      "Search reports...",        ReportsDashboard),
            "settings":     ("Settings",     None,                       SettingsView),
            "attendance":   ("Attendance",   None,                       AttendanceView),
        }

        for view_name, (title, search_placeholder, ViewClass) in view_configs.items():
            content_widget = ViewClass()
            page, top_bar = self._wrap_with_topbar(
                title, search_placeholder, content_widget)
            self._top_bars.append(top_bar)
            self.views[view_name] = page
            self.content_stack.addWidget(page)
            
            # Connect reservation form go_back signal to return to dashboard
            if view_name == "new_reservation" and hasattr(content_widget, 'go_back'):
                content_widget.go_back.connect(lambda: self.switch_view("dashboard"))

        self.content_stack.setCurrentWidget(self.views["dashboard"])

    def go_to_reservation_form(self):
        """Switch to the new reservation form view."""
        if "new_reservation" in self.views:
            self.content_stack.setCurrentWidget(self.views["new_reservation"])
            print("🔄 Switched to: new_reservation")

    def _wrap_with_topbar(self, title, search_placeholder,
                          content_widget) -> tuple[QWidget, TopBar]:
        """Wrap a content widget with a TopBar. Returns (page, top_bar)."""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        top_bar = TopBar(page)
        top_bar.setFixedHeight(TOP_BAR_HEIGHT)
        top_bar.set_title(title)
        # Placeholder values — overwritten in on_session_started()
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

    def _propagate_search(self, content_widget, text: str):
        """Forward search text to the active view if it supports it."""
        if hasattr(content_widget, "filter_by_text"):
            content_widget.filter_by_text(text)

    # ──────────────────────────────────────────────────────────
    # Navigation
    # ──────────────────────────────────────────────────────────

    def switch_view(self, view_name: str):
        if view_name in self.views:
            self.content_stack.setCurrentWidget(self.views[view_name])
            print(f"🔄 Switched to: {view_name}")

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
    # Toasts
    # ──────────────────────────────────────────────────────────

    def show_toast(self, message: str, toast_type: str = "info"):
        """Show a floating notification. Handles stacking."""
        # Calculate offset if there are existing toasts
        offset = 0
        for t in self._active_toasts:
            offset += t.height() + 8
        toast = ToastAlert(self, message, toast_type, offset_y=offset)
        toast.finished.connect(lambda: self._on_toast_finished(toast))
        self._active_toasts.append(toast)

    def _on_toast_finished(self, toast):
        if toast in self._active_toasts:
            self._active_toasts.remove(toast)
            # Optionally shift remaining toasts up? 
            # For simplicity, we just leave them where they are for now.

    # ──────────────────────────────────────────────────────────
    # Logout
    # ──────────────────────────────────────────────────────────

    def _handle_logout(self):
        """Emit logout_requested — main.py handles Session + screen swap."""
        self.logout_requested.emit()