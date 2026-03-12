from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QCalendarWidget, QFrame, QScrollArea
)
from PyQt6.QtCore import Qt, pyqtSignal, QDate
from PyQt6.QtGui import QFont, QColor, QTextCharFormat
from ui.widgets.action_buttons import Btn
from utils.api_client import APIClient
from datetime import date, timedelta

class AvailabilityCalendarView(QWidget):
    go_back = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("view_content")
        self._cached_data = {}
        self._build_ui()
        self._load_data()
        
    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(32, 24, 32, 32)
        root.setSpacing(20)
        
        # Header
        header = QHBoxLayout()
        back = Btn("Back to List", "fa5s.arrow-left", "secondary", size=40)
        back.clicked.connect(self.go_back)
        header.addWidget(back)
        header.addWidget(QLabel("Availability Calendar"), 1)
        header.addStretch()
        root.addLayout(header)
        
        # Main content
        content = QHBoxLayout()
        content.setSpacing(24)
        
        # Left: Calendar
        self.calendar = QCalendarWidget()
        self.calendar.setGridVisible(True)
        self.calendar.setVerticalHeaderFormat(QCalendarWidget.VerticalHeaderFormat.NoVerticalHeader)
        self.calendar.setObjectName("availability_calendar")
        self.calendar.currentPageChanged.connect(self._load_data)
        self.calendar.selectionChanged.connect(self._on_date_selected)
        content.addWidget(self.calendar, 3)
        
        # Right: Details for selected day
        self.details_panel = QFrame()
        self.details_panel.setObjectName("section_frame")
        self.details_lay = QVBoxLayout(self.details_panel)
        self.details_title = QLabel("Select a date")
        self.details_title.setStyleSheet("font-size: 16px; font-weight: bold;")
        self.details_lay.addWidget(self.details_title)
        self.details_content = QLabel("No date selected")
        self.details_lay.addWidget(self.details_content)
        self.details_lay.addStretch()
        content.addWidget(self.details_panel, 2)
        
        root.addLayout(content)
        
        # Legend
        legend = QHBoxLayout()
        legend.addWidget(self._legend_item("#28A745", "Open"))
        legend.addWidget(self._legend_item("#FD7E14", "Limited (<30%)"))
        legend.addWidget(self._legend_item("#DC3545", "Full"))
        root.addLayout(legend)

    def _legend_item(self, color, text):
        w = QWidget()
        l = QHBoxLayout(w)
        l.setContentsMargins(0, 0, 0, 0)
        dot = QLabel("●")
        dot.setStyleSheet(f"color: {color}; font-size: 14px;")
        lbl = QLabel(text)
        l.addWidget(dot)
        l.addWidget(lbl)
        return w

    def _load_data(self):
        # Fetch data for current month (plus buffers)
        month = self.calendar.monthShown()
        year = self.calendar.yearShown()
        
        start = date(year, month, 1) - timedelta(days=7)
        if month == 12:
            end = date(year + 1, 1, 1) + timedelta(days=7)
        else:
            end = date(year, month + 1, 1) + timedelta(days=7)
            
        params = {"start_date": start.isoformat(), "end_date": end.isoformat()}
        data = APIClient.get("/reservations/availability-summary", params=params)
        
        if not data:
            return
            
        # Update cache
        self._cached_data.update(data)
            
        # Apply formatting to calendar cells
        for date_str, info in data.items():
            dt = date.fromisoformat(date_str)
            qdt = QDate(dt.year, dt.month, dt.day)
            
            fmt = QTextCharFormat()
            if info["state"] == "full":
                fmt.setBackground(QColor("#FDECEA"))
                fmt.setForeground(QColor("#DC3545"))
            elif info["state"] == "limited":
                fmt.setBackground(QColor("#FFF3E0"))
                fmt.setForeground(QColor("#FD7E14"))
            else:
                fmt.setBackground(QColor("#E8F5E9"))
                fmt.setForeground(QColor("#28A745"))
                
            self.calendar.setDateTextFormat(qdt, fmt)

    def _on_date_selected(self):
        qdt = self.calendar.selectedDate()
        dt = date(qdt.year, qdt.month, qdt.day)
        date_str = dt.isoformat()
        self.details_title.setText(f"Details: {dt.strftime('%d %b %Y')}")
        
        # Check cache first
        if date_str in self._cached_data:
            info = self._cached_data[date_str]
            self.details_content.setText(f"Available: {info['available']} / {info['total']}")
        else:
            # Fallback to API if not in cache (should be rare)
            params = {"start_date": date_str, "end_date": date_str}
            data = APIClient.get("/reservations/availability-summary", params=params)
            
            if data and date_str in data:
                info = data[date_str]
                self._cached_data.update(data)
                self.details_content.setText(f"Available: {info['available']} / {info['total']}")
            else:
                self.details_content.setText("No data available")
