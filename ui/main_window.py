"""
Main application window with TopBar integration
"""
from PyQt6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout,
                              QStackedWidget, QVBoxLayout)
from ui.widgets.sidebar import Sidebar
from ui.widgets.top_bar import TopBar

# === VIEW IMPORTS ===
from ui.views.dashboard_view import DashboardView
from ui.views.clients.client_list_view import ClientListView
from ui.views.inventory.series_list_view import SeriesListView
from ui.views.reservations.reservation_list_view import ReservationListView
from ui.views.payments.payment_list_view import PaymentListView
from ui.views.cleaning.cleaning_queue_view import CleaningQueueView
from ui.views.reports.reports_dashboard import ReportsDashboard
from ui.views.settings.settings_view import SettingsView


class MainWindow(QMainWindow):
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
        self.sidebar.logout_clicked.connect(self.handle_logout)
        main_layout.addWidget(self.sidebar)

        # === CONTENT STACK ===
        # Styled by QSS: QStackedWidget { background-color: #f5f5f5; }
        self.content_stack = QStackedWidget()
        main_layout.addWidget(self.content_stack, stretch=1)

        self.setup_views()

    def setup_views(self):
        """Initialize all views and register them in the stack."""
        self.views = {}

        view_configs = {
            "dashboard":    ("Dashboard",    None,                       DashboardView),
            "clients":      ("Clients",      "Search clients...",        ClientListView),
            "inventory":    ("Inventory",    "Search inventory...",      SeriesListView),
            "reservations": ("Reservations", "Search reservations...",   ReservationListView),
            "payments":     ("Payments",     "Search payments...",       PaymentListView),
            "cleaning":     ("Cleaning",     "Search cleaning tasks...", CleaningQueueView),
            "reports":      ("Reports",      "Search reports...",        ReportsDashboard),
            "settings":     ("Settings",     None,                       SettingsView),
        }

        for view_name, (title, search_placeholder, ViewClass) in view_configs.items():
            content_widget = ViewClass()
            page = self._wrap_with_topbar(title, search_placeholder, content_widget)
            self.views[view_name] = page
            self.content_stack.addWidget(page)

        self.content_stack.setCurrentWidget(self.views["dashboard"])

    def _wrap_with_topbar(self, title, search_placeholder, content_widget):
        """Wrap a content widget with a TopBar.

        Page background is transparent — QStackedWidget #f5f5f5 from QSS shows through.
        TopBar white background is set via QSS TopBar / #top_bar selectors.
        """
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # === TOP BAR — fixed height, styled by QSS ===
        top_bar = TopBar(page)
        top_bar.setFixedHeight(64)
        top_bar.set_title(title)
        top_bar.set_user_name("Youness Kabour")   # TODO: pull from user session
        top_bar.set_user_role("Admin")            # TODO: pull from user session

        if search_placeholder:
            top_bar.set_search_placeholder(search_placeholder)
            top_bar.show_search()
        else:
            top_bar.hide_search()

        top_bar.search_changed.connect(lambda text: self.on_search(title, text))
        top_bar.notification_clicked.connect(self.on_notification_clicked)
        top_bar.settings_clicked.connect(self.on_settings_clicked)
        top_bar.profile_clicked.connect(self.on_profile_clicked)

        layout.addWidget(top_bar)

        # === CONTENT — fills remaining space, styled by QSS ===
        layout.addWidget(content_widget, stretch=1)

        return page

    # ──────────────────────────────────────────────
    # Navigation
    # ──────────────────────────────────────────────

    def switch_view(self, view_name):
        if view_name in self.views:
            self.content_stack.setCurrentWidget(self.views[view_name])
            print(f"🔄 Switched to: {view_name}")

    # ──────────────────────────────────────────────
    # TopBar signal handlers
    # ──────────────────────────────────────────────

    def on_search(self, view_name, text):
        print(f"🔍 Search in {view_name}: {text}")

    def on_notification_clicked(self):
        print("🔔 Notifications clicked")

    def on_settings_clicked(self):
        print("🌐 Settings clicked")

    def on_profile_clicked(self):
        print("👤 Profile clicked")

    def handle_logout(self):
        """Handle logout"""
        print("🚪 Logout clicked")
        # TODO: Add confirmation dialog
        # TODO: Close database connections
        # TODO: Return to login screeN
