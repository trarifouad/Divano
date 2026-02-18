"""
Main application window with TopBar integration
"""
from PyQt6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, 
                              QStackedWidget, QLabel, QVBoxLayout)
from PyQt6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, 
                              QStackedWidget, QLabel, QVBoxLayout)
from PyQt6.QtCore import Qt
from ui.widgets.sidebar import Sidebar
from ui.widgets.top_bar import TopBar

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Costume Rental Management System")
        self.setGeometry(100, 100, 1400, 900)
        
        self.setWindowTitle("Costume Rental Management System")
        self.setGeometry(100, 100, 1400, 900)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout (horizontal: sidebar + content)
        
        # Main layout (horizontal: sidebar + content)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # === SIDEBAR ===
        self.sidebar = Sidebar(self)
        self.sidebar.navigation_changed.connect(self.switch_view)
        self.sidebar.logout_clicked.connect(self.handle_logout)
        main_layout.addWidget(self.sidebar)
        
        # === CONTENT AREA ===
        self.content_stack = QStackedWidget()
        self.content_stack.setStyleSheet("background-color: #f5f5f5;")
        main_layout.addWidget(self.content_stack, stretch=1)
        
        # Setup views
        self.setup_views()
    
    def setup_views(self):
        """Initialize all views with TopBar"""
        self.views = {}
        
        # Define views with their titles and search placeholders
        view_configs = {
            "dashboard": ("Dashboard", None),  # None = hide search
            "clients": ("Clients", "Search clients"),
            "inventory": ("Inventory", "Search inventory"),
            "reservations": ("Reservations", "Search reservations"),
            "payments": ("Payments", "Search payments"),
            "cleaning": ("Cleaning", "Search cleaning tasks"),
            "reports": ("Reports", "Search reports"),
            "settings": ("Settings", None),  # Hide search
        }
        
        for view_name, (title, search_placeholder) in view_configs.items():
            view = self.create_view_with_topbar(title, search_placeholder)
            self.views[view_name] = view
            self.content_stack.addWidget(view)
        
        # Show dashboard by default
        self.content_stack.setCurrentWidget(self.views["dashboard"])
    
    def create_view_with_topbar(self, title, search_placeholder=None):
        """Create a view with TopBar
        
        Args:
            title: Page title
            search_placeholder: Search placeholder text (None to hide search)
        
        Returns:
            QWidget: View with TopBar
        """
        view = QWidget()
        view.setStyleSheet("background-color: #ffffff;")
        layout = QVBoxLayout(view)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # === TOP BAR ===
        top_bar = TopBar(view)
        top_bar.set_title(title)
        top_bar.set_user_name("Youcef Bouhafs")  # TODO: Get from user session
        top_bar.set_user_role("Admin")  # TODO: Get from user session
        
        # Configure search
        if search_placeholder:
            top_bar.set_search_placeholder(search_placeholder)
            top_bar.show_search()
        else:
            top_bar.hide_search()
        
        # Connect signals
        top_bar.search_changed.connect(lambda text: self.on_search(title, text))
        top_bar.notification_clicked.connect(self.on_notification_clicked)
        top_bar.settings_clicked.connect(self.on_settings_clicked)
        top_bar.profile_clicked.connect(self.on_profile_clicked)
        
        layout.addWidget(top_bar)
        
        # === CONTENT AREA ===
        content = self.create_placeholder_content(title)
        layout.addWidget(content, stretch=1)
        
        return view
    
    def create_placeholder_content(self, title):
        """Create placeholder content for a view"""
        widget = QWidget()
        widget.setStyleSheet("background-color: #f5f5f5;")
        
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Icon mapping
        icons = {
            "Dashboard": "📊",
            "Clients": "👥",
            "Inventory": "👔",
            "Reservations": "📅",
            "Payments": "💳",
            "Cleaning": "🧼",
            "Reports": "📈",
            "Settings": "⚙️",
        }
        
        icon = icons.get(title, "📄")
        
        label = QLabel(f"{icon}\n{title} View")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("""
            font-size: 48px;
            color: #95a5a6;
            font-weight: bold;
            padding: 40px;
        """)
        layout.addWidget(label)
        
        subtitle = QLabel("Content coming soon...")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("font-size: 18px; color: #bdc3c7;")
        layout.addWidget(subtitle)
        
        return widget
    
    def switch_view(self, view_name):
        """Switch to a different view"""
        if view_name in self.views:
            self.content_stack.setCurrentWidget(self.views[view_name])
            print(f"🔄 Switched to: {view_name}")
    
    def on_search(self, view_name, text):
        """Handle search in a view"""
        print(f"🔍 Search in {view_name}: {text}")
        # TODO: Implement search functionality
    
    def on_notification_clicked(self):
        """Handle notification button click"""
        print("🔔 Notifications clicked")
        # TODO: Show notifications panel
    
    def on_settings_clicked(self):
        """Handle settings button click"""
        print("🌐 Settings/Language clicked")
        # TODO: Show settings menu
    
    def on_profile_clicked(self):
        """Handle profile click"""
        print("👤 Profile clicked")
        # TODO: Show profile menu or navigate to profile page
    
    def handle_logout(self):
        """Handle logout"""
        print("🚪 Logout clicked")
        # TODO: Add confirmation dialog
        # TODO: Close database connections
        # TODO: Return to login screeN