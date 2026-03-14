"""
toast.py
--------
Modern, animated toast notification system for success and error messages.
Features fade-in and slide-down animations.
"""

from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QLabel, QFrame, 
    QGraphicsDropShadowEffect, QApplication, QMainWindow
)

from PyQt6.QtCore import (
    Qt, QTimer, QPropertyAnimation, QPoint, 
    QEasingCurve, pyqtProperty, pyqtSignal
)
from PyQt6.QtGui import QColor, QFont, QPainter

import qtawesome as qta

# ── Design Tokens ───────────────────────────────────────────────────────────
TYPE_CONFIG = {
    "success": {
        "bg": "#F0FDF4",
        "border": "#BBF7D0",
        "icon": "fa5s.check-circle",
        "icon_color": "#15803D",
        "text": "#166534"
    },
    "error": {
        "bg": "#FEF2F2",
        "border": "#FECACA",
        "icon": "fa5s.exclamation-circle",
        "icon_color": "#B91C1C",
        "text": "#991B1B"
    },
    "info": {
        "bg": "#EFF6FF",
        "border": "#BFDBFE",
        "icon": "fa5s.info-circle",
        "icon_color": "#1D4ED8",
        "text": "#1E40AF"
    },
     "warning": {
        "bg": "#FFFBEB",
        "border": "#FDE68A",
        "icon": "fa5s.exclamation-triangle",
        "icon_color": "#B45309",
        "text": "#92400E"
    }
}

class ToastAlert(QWidget):
    """
    Floating animated notification widget (Child of MainWindow).
    
    Usage:
        ToastAlert.show_message(parent, "Task completed successfully", "success")
    """
    
    finished = pyqtSignal()

    def __init__(self, parent, message, toast_type="success", duration=3000, offset_y=0):
        # Ensure we have a parent window
        if parent is None:
            parent = self._find_main_window()
        else:
            p_win = parent.window()
            if p_win: parent = p_win

        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlags(Qt.WindowType.Widget)
        self._cfg = TYPE_CONFIG.get(toast_type, TYPE_CONFIG["info"])
        self._duration = duration
        self._parent = parent
        self._offset_y = offset_y
        self.setFixedSize(480, 80)
        
        # Shadow Effect
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(25)
        shadow.setOffset(0, 6)
        shadow.setColor(QColor(0, 0, 0, 60))
        self.setGraphicsEffect(shadow)
        
        # Layout
        lay = QHBoxLayout(self)
        lay.setContentsMargins(24, 16, 24, 16)
        lay.setSpacing(18)



        
        # Icon
        icon_lbl = QLabel()
        icon_lbl.setPixmap(qta.icon(self._cfg["icon"], color=self._cfg["icon_color"]).pixmap(24, 24))
        lay.addWidget(icon_lbl)
        
        # Message
        msg_lbl = QLabel(message)
        msg_lbl.setStyleSheet(f"color: {self._cfg['text']}; font-family: 'Poppins'; font-size: 15px; font-weight: 600;")
        msg_lbl.setWordWrap(True)
        lay.addWidget(msg_lbl, 1)
        
        # Close button
        close_btn = QLabel()
        close_btn.setPixmap(qta.icon("fa5s.times", color="#9CA3AF").pixmap(18, 18))
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.mousePressEvent = lambda _: self.hide_toast()
        lay.addWidget(close_btn)


        
        # Timer to start dismissal

        self._timer = QTimer(self)
        self._timer.setInterval(duration)
        self._timer.timeout.connect(self.hide_toast)
        
        # Position and Show
        self.show()
        self.raise_()
        # Defer animation to next event loop cycle to ensure parent geometry is stable
        QTimer.singleShot(10, self._start_entry_animation)


    def _start_entry_animation(self):
        # Position: Center Top of Parent (Local coordinates)
        if not self._parent: return
        parent_w = self._parent.width()
        toast_w = self.width()
        start_x = (parent_w - toast_w) // 2
        # Start slightly hidden at the top
        start_y = -self.height() + self._offset_y
        end_y = 24 + self._offset_y
        self.move(start_x, start_y)
        self._pos_anim = QPropertyAnimation(self, b"pos")
        self._pos_anim.setDuration(500)
        self._pos_anim.setStartValue(QPoint(start_x, start_y))
        self._pos_anim.setEndValue(QPoint(start_x, end_y))
        self._pos_anim.setEasingCurve(QEasingCurve.Type.OutBack)
        self._pos_anim.start()
        self._timer.start()


    def paintEvent(self, event):
        """Manually paint background and border for reliable transparency."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Draw background with rounded corners
        rect = self.rect().adjusted(2, 2, -2, -2)
        painter.setBrush(QColor(self._cfg["bg"]))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(rect, 12, 12)
        
        # Draw border
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QColor(self._cfg["border"]))
        painter.drawRoundedRect(rect, 12, 12)
        
        painter.end()








    def hide_toast(self):
        self._timer.stop()
        
        # Slide up slightly
        curr_pos = self.pos()
        self._slide_up = QPropertyAnimation(self, b"pos")
        self._slide_up.setDuration(300)
        self._slide_up.setStartValue(curr_pos)
        self._slide_up.setEndValue(QPoint(curr_pos.x(), curr_pos.y() - 20))
        self._slide_up.finished.connect(self._on_finished)
        
        self._slide_up.start()


    def _on_finished(self):
        self.finished.emit()
        self.close()

    def _find_main_window(self):
        """Find the active QMainWindow in the application."""
        for widget in QApplication.topLevelWidgets():
            if isinstance(widget, QMainWindow):
                return widget
        return None

    @staticmethod
    def show_message(parent, message, toast_type="success", duration=3000):
        """
        Main entry point. Automatically handles stacking if parent is MainWindow.
        """
        if parent is None:
            # Try to find it
            for widget in QApplication.topLevelWidgets():
                if isinstance(widget, QMainWindow):
                    parent = widget
                    break
        
        if parent and hasattr(parent, "show_toast"):
            # Use the MainWindow's stacking logic
            parent.show_toast(message, toast_type)
            return None
        
        # Fallback to simple show
        return ToastAlert(parent, message, toast_type, duration)

