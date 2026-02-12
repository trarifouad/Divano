from PyQt6.QtWidgets import QPushButton, QHBoxLayout, QLabel
from PyQt6.QtCore import Qt, QPropertyAnimation, QSize, QRect
from PyQt6.QtGui import QFont

class NavButton(QPushButton):
    """Custom navigation button with icon and active state with hover animation"""
    
    def __init__(self, text, icon_text="", parent=None):
        super().__init__(parent)
        
        # Use a layout for better control over spacing and alignment
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(15, 0, 15, 0)
        self.layout.setSpacing(8)
        self.layout.setAlignment(Qt.AlignmentFlag.AlignLeft)
        
        # Icon Label
        self.icon_label = QLabel(icon_text)
        self.icon_label.setObjectName("nav_icon")
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_label.setFixedSize(24, 24) # Fixed size for alignment
        
        # Text Label
        self.text_label = QLabel(text)
        self.text_label.setObjectName("nav_text")
        
        self.layout.addWidget(self.icon_label)
        self.layout.addWidget(self.text_label)
        self.layout.addStretch()
        
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(50)
        
        # Setup hover animation
        self.animation = QPropertyAnimation(self, b"geometry")
        self.animation.setDuration(150)  # 150ms animation
        
        self.original_geometry = None
        # Font and styles are now handled by QSS
    
    def enterEvent(self, event):
        """Handle hover enter with scale animation"""
        super().enterEvent(event)
        
        if self.original_geometry is None:
            self.original_geometry = self.geometry()
        
        # Stop any existing animation
        if self.animation.state():
            self.animation.stop()
        
        # Scale up: make button slightly bigger
        geom = self.original_geometry
        scale_factor = 1.05  # 5% larger
        
        # Calculate new geometry (centered scaling effect)
        new_width = int(geom.width() * scale_factor)
        new_height = int(geom.height() * scale_factor)
        new_x = geom.x() - (new_width - geom.width()) // 2
        new_y = geom.y() - (new_height - geom.height()) // 2
        
        self.animation.setStartValue(geom)
        self.animation.setEndValue(QRect(new_x, new_y, new_width, new_height))
        self.animation.start()
    
    def leaveEvent(self, event):
        """Handle hover leave with reverse animation"""
        super().leaveEvent(event)
        
        if self.original_geometry is None:
            return
        
        # Stop any existing animation
        if self.animation.state():
            self.animation.stop()
        
        # Scale back down to original size
        self.animation.setStartValue(self.geometry())
        self.animation.setEndValue(self.original_geometry)
        self.animation.start()