"""
Dashboard View - Main overview screen
"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel


class DashboardView(QWidget):
    """Dashboard overview"""

    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        """Setup dashboard UI"""
        layout = QVBoxLayout(self)

        # Placeholder
        label = QLabel("Dashboard - Overview of rental statistics")
        layout.addWidget(label)

        # TODO: Add dashboard widgets
        # - Active reservations count
        # - Revenue summary
        # - Pieces in cleaning
        # - Upcoming reservations
