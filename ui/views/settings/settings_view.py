"""
Settings View
Application configuration and preferences.
"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt


class SettingsView(QWidget):
    """
    Settings – configuration panel.

    Will contain tabs:
    - Business Settings (company info, rental rules, categories)
    - User Management (username, password)
    - Backup & Restore (manual/auto backup, export CSV)
    - Notification Preferences (quiet hours, per-type toggles, sounds)
    - About
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        self.setObjectName("settings_placeholder")
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        icon_label = QLabel("⚙️\nSettings View")
        icon_label.setObjectName("settings_placeholder_icon")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_label)

        sub_label = QLabel("Content coming soon...")
        sub_label.setObjectName("settings_placeholder_sub")
        sub_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(sub_label)