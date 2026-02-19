"""
Test file to preview all StatusBadge variations.
Run with:

    python tests/test_status_badges.py
"""

import sys
from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QGridLayout,
    QLabel,
)
from PyQt6.QtCore import Qt

# Import from your project
from ui.widgets import StatusBadge


class StatusBadgeTestWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("StatusBadge — Visual Test")
        self.resize(900, 500)
        self.setStyleSheet("background-color: #F8F9FA;")

        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel("All Status Badges Preview")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 22px; font-weight: 600;")
        main_layout.addWidget(title)

        grid = QGridLayout()
        grid.setSpacing(20)

        statuses = [
            # Inventory
            "available", "reserved", "rented",
            "cleaning", "damaged", "lost",
            "maintenance",

            # Condition
            "new", "good", "fair",

            # General
            "active", "inactive",
            "low stock", "all rented"
        ]

        row = 0
        col = 0

        for status in statuses:
            badge = StatusBadge(status)

            container = QWidget()
            container_layout = QVBoxLayout(container)
            container_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            container_layout.addWidget(badge)

            grid.addWidget(container, row, col)

            col += 1
            if col == 4:
                col = 0
                row += 1

        main_layout.addLayout(grid)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = StatusBadgeTestWindow()
    window.show()
    sys.exit(app.exec())
