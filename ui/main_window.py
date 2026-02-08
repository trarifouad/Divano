"""
Main Window - Application entry point UI
"""

from PyQt6.QtWidgets import QMainWindow, QWidget, QHBoxLayout
from PyQt6.QtCore import Qt


class MainWindow(QMainWindow):
    """Main application window"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("DIVANO")
        self.setMinimumSize(1200, 800)

        # Setup UI
        self.setup_ui()

    def setup_ui(self):
        """Setup the main window UI"""
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # TODO: Add sidebar and main content area
        # from ui.widgets.sidebar import Sidebar
        # from ui.views.dashboard_view import DashboardView
        #
        # self.sidebar = Sidebar()
        # self.content_area = DashboardView()
        #
        # main_layout.addWidget(self.sidebar)
        # main_layout.addWidget(self.content_area)
