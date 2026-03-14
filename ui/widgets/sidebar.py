from functools import partial
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QPushButton,
                              QFrame, QSpacerItem, QSizePolicy, QHBoxLayout)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap
from .nav_button import NavButton

class Sidebar(QWidget):
    """Professional sidebar with navigation"""
    
    # Constants
    SIDEBAR_WIDTH = 300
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

        # Small spacer between header and nav section
        main_layout.addSpacing(50)  

        # === NAVIGATION SECTION ===
        nav_layout = QVBoxLayout()
        nav_layout.setSpacing(10)  # spacing between nav buttons
        self.nav_buttons = {}
        
        # Use QtAwesome icon names (from FontAwesome 5 Solid)
        # Format: "fa5s.icon-name" or "fa5b.icon-name" (b for brands)
        nav_items = [
            ("dashboard", "Dashboard", "fa5s.home"),
            ("inventory", "Inventory", "fa5s.tshirt"),
            ("reservations", "Reservations", "fa5s.calendar-check"),
            ("clients", "Clients", "fa5s.users"),

            ("finances", "Finances", "fa5s.wallet"),
            ("cleaning", "Cleaning", "fa5s.broom"),
            ("attendance", "Attendance", "fa5s.clock"),
        ]
        
        for view_name, display_name, icon in nav_items:
            btn = NavButton(display_name, icon)
            btn.clicked.connect(partial(self.on_nav_clicked, view_name))
            self.nav_buttons[view_name] = btn
            nav_layout.addWidget(btn)

        main_layout.addLayout(nav_layout)

        # Large spacer between nav section and bottom section
        main_layout.addStretch(1)  # <-- expanding space

        # === BOTTOM SECTION ===
        bottom_layout = QVBoxLayout()
        bottom_layout.setSpacing(5)

        # Divider line above SYSTEM
        divider = QFrame()
        divider.setObjectName("system_divider")
        divider.setFrameShape(QFrame.Shape.HLine)
        divider.setFixedHeight(1)
        bottom_layout.addWidget(divider)
        bottom_layout.addSpacing(4)

        bottom_label = QLabel("SYSTEM")
        bottom_label.setObjectName("system_section_label")
        bottom_layout.addWidget(bottom_label)

        reports_btn = NavButton("Reports", "fa5s.chart-line")
        reports_btn.clicked.connect(partial(self.on_nav_clicked, "reports"))
        self.nav_buttons["reports"] = reports_btn
        bottom_layout.addWidget(reports_btn)

        self._settings_btn = NavButton("Settings", "fa5s.cog")
        self._settings_btn.clicked.connect(partial(self.on_nav_clicked, "settings"))
        self.nav_buttons["settings"] = self._settings_btn
        bottom_layout.addWidget(self._settings_btn)

        logout_btn = QPushButton("  🚪  Logout")
        logout_btn.setObjectName("logout_btn")
        logout_btn.setMinimumHeight(self.LOGOUT_BTN_HEIGHT)
        logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        logout_btn.clicked.connect(self.logout_clicked.emit)
        bottom_layout.addWidget(logout_btn)

        main_layout.addLayout(bottom_layout)

        self.set_active_view("dashboard")
        
    def create_header(self):
        header = QWidget()
        header.setFixedHeight(self.HEADER_HEIGHT)

        layout = QHBoxLayout(header)
        layout.setSpacing(2)  # small space between D and ivano
        layout.setContentsMargins(10, 0, 10, 0)  # optional: small left/right margin

        # LOGO
        logo = QLabel()
        import os
        _HERE = os.path.dirname(os.path.abspath(__file__))  
        pixmap = QPixmap(os.path.join(_HERE, "..", "resources", "logo.svg"))

        pixmap = pixmap.scaled(30, 30, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        logo.setPixmap(pixmap)
        logo.setObjectName("header_logo")
        logo.setAlignment(Qt.AlignmentFlag.AlignVCenter)  # vertically center
        layout.addWidget(logo)

        # TITLE
        title = QLabel("ivano")
        title.setObjectName("header_title")
        title.setAlignment(Qt.AlignmentFlag.AlignVCenter)  # vertically center
        layout.addWidget(title)

        # Align everything to left
        layout.addStretch(1)  # push content to the left

        return header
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
        
        # Uncheck previous button
        if self.current_button:
            self.current_button.setChecked(False)
        
        # Check new button
        btn = self.nav_buttons[view_name]
        btn.setChecked(True)
        self.current_button = btn
    
    def set_settings_visible(self, visible: bool):
        """Show or hide the Settings button (hidden for employees)."""
        self._settings_btn.setVisible(visible)

    def apply_styles(self):
        """Apply sidebar background styles"""
        # Styling moved to QSS
        pass