"""
TopBar widget - Reusable header for all views
"""
from PyQt6.QtWidgets import (QWidget, QHBoxLayout, QLabel, QLineEdit, 
                              QPushButton, QFrame, QVBoxLayout)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap, QPainter
try:
    import qtawesome as qta
    QTAWESOME_AVAILABLE = True
except ImportError:
    QTAWESOME_AVAILABLE = False

class TopBar(QWidget):
    """Professional top bar with search, notifications, and user profile"""
    
    # Signals
    search_changed = pyqtSignal(str)
    notification_clicked = pyqtSignal()
    settings_clicked = pyqtSignal()
    profile_clicked = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("top_bar")
        self.setFixedHeight(60)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the top bar UI"""
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(30, 0, 30, 0)
        main_layout.setSpacing(20)
        
        # === LEFT SECTION: Page Title ===
        self.title_label = QLabel("Dashboard")
        self.title_label.setObjectName("page_title")
        self.title_label.setMinimumWidth(180)  # Fixed width to prevent search container from shifting
        main_layout.addWidget(self.title_label)
        
        # Spacer
        main_layout.addStretch()
        
        # === CENTER SECTION: Search Bar ===
        self.search_container = QWidget()
        self.search_container.setObjectName("search_container")
        search_layout = QHBoxLayout(self.search_container)
        search_layout.setContentsMargins(15, 0, 15, 0)
        search_layout.setSpacing(8)
        
        # Search icon
        search_icon = QLabel()
        search_icon.setObjectName("search_icon")
        if QTAWESOME_AVAILABLE:
            icon = qta.icon('fa5s.search', color="#0e3c63")
            pixmap = icon.pixmap(16, 16)
            search_icon.setPixmap(pixmap)
        else:
            search_icon.setText("🔍")
        search_layout.addWidget(search_icon)
        
        # Search input
        self.search_input = QLineEdit()
        self.search_input.setObjectName("search_input")
        self.search_input.setPlaceholderText("Search")
        self.search_input.setMinimumWidth(300)
        self.search_input.textChanged.connect(self.search_changed.emit)
        search_layout.addWidget(self.search_input)
        
        main_layout.addWidget(self.search_container)
        
        # Spacer
        main_layout.addStretch()
        
        # === RIGHT SECTION: Icons and User Profile ===
        
        # Language/Settings Icon
        self.settings_btn = QPushButton()
        self.settings_btn.setObjectName("icon_button")
        self.settings_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.settings_btn.setFixedSize(40, 40)

        if QTAWESOME_AVAILABLE:
            icon = qta.icon('fa5s.globe', color='#495057')
            self.settings_btn.setIcon(icon)
            self.settings_btn.setIconSize(self.settings_btn.size() * 0.5)
        else:
            self.settings_btn.setText("🌐")

        self.settings_btn.clicked.connect(self.settings_clicked.emit)

        # Notification Icon
        self.notification_btn = QPushButton()
        self.notification_btn.setObjectName("icon_button")
        self.notification_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.notification_btn.setFixedSize(40, 40)

        if QTAWESOME_AVAILABLE:
            icon = qta.icon('fa5s.bell', color='#495057')
            self.notification_btn.setIcon(icon)
            self.notification_btn.setIconSize(self.notification_btn.size() * 0.5)
        else:
            self.notification_btn.setText("🔔")

        self.notification_btn.clicked.connect(self.notification_clicked.emit)

        # 🔥 ICON CONTAINER (NEW)
        self.icon_container = QWidget()
        icon_layout = QHBoxLayout(self.icon_container)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_layout.setSpacing(6)  # 👈 Adjust this value (try 4–8)

        icon_layout.addWidget(self.settings_btn)
        icon_layout.addWidget(self.notification_btn)

        main_layout.addWidget(self.icon_container)
        
        # User Profile Section
        self.profile_container = QWidget()
        self.profile_container.setObjectName("profile_container")
        self.profile_container.setCursor(Qt.CursorShape.PointingHandCursor)
        profile_layout = QHBoxLayout(self.profile_container)
        profile_layout.setContentsMargins(12, 8, 12, 8)
        profile_layout.setSpacing(12)
        
        # User info (name + role)
        user_info_layout = QVBoxLayout()
        user_info_layout.setSpacing(2)
        
        self.user_name_label = QLabel("User Name")
        self.user_name_label.setObjectName("user_name")
        user_info_layout.addWidget(self.user_name_label)
        
        self.user_role_label = QLabel("Admin")
        self.user_role_label.setObjectName("user_role")
        user_info_layout.addWidget(self.user_role_label)
        
        profile_layout.addLayout(user_info_layout)
        
        # Profile picture
        self.profile_picture = QLabel()
        self.profile_picture.setObjectName("profile_picture")
        self.profile_picture.setFixedSize(40, 40)
        self.profile_picture.setScaledContents(True)
        
        # Set default profile picture
        self.set_default_profile_picture()
        
        profile_layout.addWidget(self.profile_picture)
        
        # Make profile clickable
        self.profile_container.mousePressEvent = lambda e: self.profile_clicked.emit()
        
        main_layout.addWidget(self.profile_container)
    
    def set_default_profile_picture(self):
        """Set a default circular profile picture"""
        # Create a circular placeholder
        pixmap = QPixmap(40, 40)
        pixmap.fill(Qt.GlobalColor.transparent)
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Draw circle background
        painter.setBrush(Qt.GlobalColor.lightGray)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(0, 0, 40, 40)
        
        painter.end()
        
        self.profile_picture.setPixmap(pixmap)
    
    def set_title(self, title):
        """Set the page title"""
        self.title_label.setText(title)
    
    def set_user_name(self, name):
        """Set the user name"""
        self.user_name_label.setText(name)
    
    def set_user_role(self, role):
        """Set the user role"""
        self.user_role_label.setText(role)
    
    def set_profile_picture(self, image_path):
        """Set the profile picture from file path"""
        try:
            pixmap = QPixmap(image_path)
            if not pixmap.isNull():
                # Make circular
                pixmap = pixmap.scaled(40, 40, Qt.AspectRatioMode.KeepAspectRatioByExpanding, 
                                     Qt.TransformationMode.SmoothTransformation)
                
                # Create circular mask
                circular = QPixmap(40, 40)
                circular.fill(Qt.GlobalColor.transparent)
                
                painter = QPainter(circular)
                painter.setRenderHint(QPainter.RenderHint.Antialiasing)
                painter.setBrush(pixmap)
                painter.setPen(Qt.PenStyle.NoPen)
                painter.drawEllipse(0, 0, 40, 40)
                painter.end()
                
                self.profile_picture.setPixmap(circular)
        except Exception as e:
            print(f"Error loading profile picture: {e}")
            self.set_default_profile_picture()
    
    def hide_search(self):
        """Hide the search bar"""
        self.search_container.hide()
    
    def show_search(self):
        """Show the search bar"""
        self.search_container.show()
    
    def set_search_placeholder(self, text):
        """Set the search placeholder text"""
        self.search_input.setPlaceholderText(text)