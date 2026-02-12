from functools import partial
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QPushButton,
                              QFrame, QSpacerItem, QSizePolicy, QHBoxLayout)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from .nav_button import NavButton

class Sidebar(QWidget):
    """Professional sidebar with navigation"""
    
    # Constants
    SIDEBAR_WIDTH = 280
    HEADER_HEIGHT = 80
    USER_SECTION_HEIGHT = 70
    LOGOUT_BTN_HEIGHT = 50
    
    # Signals
    navigation_changed = pyqtSignal(str)
    logout_clicked = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_button = None
        self.setFixedWidth(self.SIDEBAR_WIDTH)
        
        self.setup_ui()
        self.apply_styles()
        
    def setup_ui(self):
        """Setup the sidebar UI"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # === HEADER ===
        self.header = self.create_header()
        main_layout.addWidget(self.header)
        main_layout.addWidget(self.create_separator())
        
        # === USER SECTION ===
        self.user_section = self.create_user_section()
        main_layout.addWidget(self.user_section)
        main_layout.addWidget(self.create_separator())
        
        # === NAVIGATION ===
        nav_label = QLabel("MAIN MENU")
        nav_label.setObjectName("nav_section_label")
        main_layout.addWidget(nav_label)
        
        # Navigation buttons
        self.nav_buttons = {}
        nav_items = [
            ("dashboard", "Dashboard", "📊"),
            ("clients", "Clients", "👥"),
            ("inventory", "Inventory", "👔"),
            ("reservations", "Reservations", "📅"),
            ("payments", "Payments", "💳"),
            ("cleaning", "Cleaning", "🧼"),
        ]
        
        for view_name, display_name, icon in nav_items:
            btn = NavButton(display_name, icon)
            btn.clicked.connect(partial(self.on_nav_clicked, view_name))
            self.nav_buttons[view_name] = btn
            main_layout.addWidget(btn)
        
        # Spacer
        main_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, 
                                         QSizePolicy.Policy.Expanding))
        
        # === BOTTOM SECTION ===
        main_layout.addWidget(self.create_separator())
        
        bottom_label = QLabel("SYSTEM")
        bottom_label.setObjectName("system_section_label")
        main_layout.addWidget(bottom_label)
        
        # Reports & Settings
        reports_btn = NavButton("Reports", "📈")
        reports_btn.clicked.connect(partial(self.on_nav_clicked, "reports"))
        self.nav_buttons["reports"] = reports_btn
        main_layout.addWidget(reports_btn)
        
        settings_btn = NavButton("Settings", "⚙️")
        settings_btn.clicked.connect(partial(self.on_nav_clicked, "settings"))
        self.nav_buttons["settings"] = settings_btn
        main_layout.addWidget(settings_btn)
        
        # Logout
        logout_btn = QPushButton("  🚪  Logout")
        logout_btn.setObjectName("logout_btn")
        logout_btn.setMinimumHeight(self.LOGOUT_BTN_HEIGHT)
        logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        logout_btn.clicked.connect(self.logout_clicked.emit)
        main_layout.addWidget(logout_btn)
        
        # Set default
        self.set_active_view("dashboard")
    
    def create_header(self):
        """Create logo/title header.
        
        Returns:
            QWidget: Header widget with application title and subtitle.
        """
        header = QWidget()
        header.setFixedHeight(self.HEADER_HEIGHT)
        
        layout = QVBoxLayout(header)
        layout.setContentsMargins(20, 20, 20, 10)
        
        # Title
        title = QLabel("Divano")
        title.setObjectName("header_title")
        layout.addWidget(title)
        
        # Subtitle
        subtitle = QLabel("Management System")
        subtitle.setObjectName("header_subtitle")
        layout.addWidget(subtitle)
        
        return header
    
    def create_user_section(self):
        """Create user profile section.
        
        Returns:
            QWidget: User profile widget displaying avatar, name, and role.
        """
        user_widget = QWidget()
        user_widget.setFixedHeight(self.USER_SECTION_HEIGHT)
        user_widget.setObjectName("user_widget")
        
        layout = QHBoxLayout(user_widget)
        layout.setContentsMargins(15, 10, 15, 10)
        
        # Avatar
        avatar = QLabel("👤")
        avatar.setObjectName("user_avatar")
        avatar.setFixedSize(45, 45)
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(avatar)
        
        # User info
        info_layout = QVBoxLayout()
        info_layout.setSpacing(2)
        
        name_label = QLabel("Younes Kabour")
        name_label.setObjectName("user_name")
        info_layout.addWidget(name_label)
        
        role_label = QLabel("Administrator")
        role_label.setObjectName("user_role")
        info_layout.addWidget(role_label)
        
        layout.addLayout(info_layout)
        layout.addStretch()
        
        return user_widget
    
    def create_separator(self):
        """Create separator line.
        
        Returns:
            QFrame: Horizontal separator line.
        """
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFixedHeight(1)
        line.setObjectName("separator_line")
        return line
    
    def on_nav_clicked(self, view_name):
        """Handle navigation button click.
        
        Args:
            view_name (str): Name of the view to navigate to.
        """
        self.set_active_view(view_name)
        self.navigation_changed.emit(view_name)
    
    def set_active_view(self, view_name):
        """Set active navigation item.
        
        Args:
            view_name (str): Name of the view to activate. Must exist in nav_buttons.
        """
        if view_name not in self.nav_buttons:
            return  # Silently ignore invalid views
        
        if self.current_button:
            self.current_button.setChecked(False)
        
        btn = self.nav_buttons[view_name]
        btn.setChecked(True)
        self.current_button = btn
    
    def apply_styles(self):
        """Apply sidebar background styles"""
        # Styling moved to QSS
        pass