from PyQt6.QtWidgets import QPushButton, QHBoxLayout, QLabel
from PyQt6.QtCore import Qt, QPropertyAnimation, QRect
from PyQt6.QtGui import QIcon, QPixmap

try:
    import qtawesome as qta
    QTAWESOME_AVAILABLE = True
except ImportError:
    QTAWESOME_AVAILABLE = False
    print("⚠️ QtAwesome not installed. Run: pip install QtAwesome")

class NavButton(QPushButton):
    """Custom navigation button with icon and hover animation"""
    
    def __init__(self, text, icon_name=None, parent=None):
        super().__init__(parent)
        
        self.icon_name = icon_name
        self.use_qtawesome = QTAWESOME_AVAILABLE and icon_name and not icon_name.endswith('.svg')
        
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(15, 0, 15, 0)
        self.layout.setSpacing(8)
        self.layout.setAlignment(Qt.AlignmentFlag.AlignLeft)
        
        # Icon
        self.icon_label = QLabel()
        self.icon_label.setObjectName("nav_icon")
        self.icon_label.setFixedSize(24, 24)
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Initialize with grey/inactive color
        if icon_name:
            self.update_icon("#9F9F9F")
        
        # Text
        self.text_label = QLabel(text)
        self.text_label.setObjectName("nav_text")
        
        self.layout.addWidget(self.icon_label)
        self.layout.addWidget(self.text_label)
        self.layout.addStretch()
        
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(50)
        
        # Hover animation
        self.animation = QPropertyAnimation(self, b"geometry")
        self.animation.setDuration(150)
        self.original_geometry = None
    
    def update_icon(self, color):
        """Update icon with the specified color"""
        if not self.icon_name:
            return
        
        if self.use_qtawesome and QTAWESOME_AVAILABLE:
            # Use QtAwesome - this ALWAYS works
            try:
                icon = qta.icon(self.icon_name, color=color)
                pixmap = icon.pixmap(24, 24)
                self.icon_label.setPixmap(pixmap)
                print(f"✅ QtAwesome icon updated: {self.icon_name} → {color}")
            except Exception as e:
                print(f"❌ QtAwesome error: {e}")
                # Fallback to text
                self.icon_label.setText(self.icon_name[0] if self.icon_name else "?")
        else:
            # Fallback: Just display as text (emoji or first char)
            self.icon_label.setText(self.icon_name)
            font = self.icon_label.font()
            font.setPointSize(16)
            self.icon_label.setFont(font)
            print(f"ℹ️ Using text icon: {self.icon_name}")
    
    def setChecked(self, checked):
        """Override to update icon color when checked state changes"""
        super().setChecked(checked)
        
        if checked:
            self.update_icon("#243350")  # Active blue
        else:
            self.update_icon("#9F9F9F")  # Inactive grey
        
        print(f"{'🟦' if checked else '⬜'} {self.text_label.text()}: {'ACTIVE' if checked else 'inactive'}")
    
    def enterEvent(self, event):
        super().enterEvent(event)
        if self.original_geometry is None:
            self.original_geometry = self.geometry()
        
        if self.animation.state():
            self.animation.stop()
        
        geom = self.original_geometry
        scale_factor = 1.05
        new_width = int(geom.width() * scale_factor)
        new_height = int(geom.height() * scale_factor)
        new_x = geom.x() - (new_width - geom.width()) // 2
        new_y = geom.y() - (new_height - geom.height()) // 2
        
        self.animation.setStartValue(geom)
        self.animation.setEndValue(QRect(new_x, new_y, new_width, new_height))
        self.animation.start()
    
    def leaveEvent(self, event):
        super().leaveEvent(event)
        if self.original_geometry is None:
            return
        if self.animation.state():
            self.animation.stop()
        self.animation.setStartValue(self.geometry())
        self.animation.setEndValue(self.original_geometry)
        self.animation.start()