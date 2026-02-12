"""
Main application window
"""
from PyQt6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, 
                              QStackedWidget, QLabel, QVBoxLayout)
from PyQt6.QtCore import Qt
from ui.widgets.sidebar import Sidebar

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Costume Rental Management System")
        self.setGeometry(100, 100, 1400, 900)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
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
        main_layout.addWidget(self.content_stack, stretch=1)
        
        # Setup views
        self.setup_views()
    
    def setup_views(self):
        """Initialize placeholder views for now"""
        views = {
            "dashboard": ("📊", "Dashboard"),
            "clients": ("👥", "Clients"),
            "inventory": ("👔", "Inventory"),
            "reservations": ("📅", "Reservations"),
            "payments": ("💳", "Payments"),
            "cleaning": ("🧼", "Cleaning"),
            "reports": ("📈", "Reports"),
            "settings": ("⚙️", "Settings"),
        }
        
        self.views = {}
        for view_name, (icon, label) in views.items():
            view = self.create_placeholder_view(icon, label)
            self.views[view_name] = view
            self.content_stack.addWidget(view)
        
        # Show dashboard by default
        self.content_stack.setCurrentWidget(self.views["dashboard"])
    
    def create_placeholder_view(self, icon, text):
        """Create a placeholder view"""
        widget = QWidget()
        widget.setStyleSheet("background-color: #ecf0f1;")
        
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        label = QLabel(f"{icon}\n{text} View")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("""
            font-size: 48px;
            color: #95a5a6;
            font-weight: bold;
            padding: 40px;
        """)
        layout.addWidget(label)
        
        subtitle = QLabel("Comings oon...")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("font-size: 18px; color: #bdc3c7;")
        layout.addWidget(subtitle)
        
        return widget
    
    def switch_view(self, view_name):
        """Switch to a different view"""
        if view_name in self.views:
            self.content_stack.setCurrentWidget(self.views[view_name])
            print(f"📄 Switched to: {view_name}")
    
    def handle_logout(self):
        """Handle logout"""
        print("🚪 Logout clicked")
        # TODO: Add confirmation dialog
        # TODO: Close database connections
        # TODO: Return to login screen