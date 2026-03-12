"""
First time setup as single form (no steps/wizard).
All fields visible at once: name + password + confirm.
"""

from __future__ import annotations

import qtawesome as qta
from PyQt6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QLineEdit,
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont


class FirstRunSingleForm(QDialog):
    finished_setup = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Setup — Create Owner Account")
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.WindowTitleHint)
        self.setModal(True)
        self.setObjectName("first_run_dialog")
        self.setFixedSize(460, 580)
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Header
        header = QFrame()
        header.setObjectName("form_header")
        header.setFixedHeight(64)
        hl = QHBoxLayout(header)
        hl.setContentsMargins(24, 0, 24, 0)
        hl.setSpacing(12)

        ico = QLabel()
        ico.setPixmap(qta.icon("fa5s.user-shield", color="#ffffff").pixmap(20, 20))
        hl.addWidget(ico)

        htitle = QLabel("Account Setup")
        htitle.setObjectName("form_header_title")
        hl.addWidget(htitle)
        hl.addStretch()
        root.addWidget(header)

        # Content area
        content = QWidget()
        content.setObjectName("first_run_content")
        cl = QVBoxLayout(content)
        cl.setContentsMargins(8, 12,8, 12)
        cl.setSpacing(12)

        # Welcome section
        welcome_title = QLabel("Welcome! Let's create your owner account.")
        welcome_title.setObjectName("auth_wizard_title")
        welcome_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        welcome_title.setWordWrap(True)
        cl.addWidget(welcome_title)

        # Form card
        form_card = QFrame()
        form_card.setObjectName("form_card")
        fl = QVBoxLayout(form_card)
        fl.setContentsMargins(12, 20, 12, 20)
        fl.setSpacing(2)

        # Name field
        name_label = QLabel("Your Full Name")
        name_label.setObjectName("form_label")
        fl.addWidget(name_label)
        self._name = QLineEdit()
        self._name.setObjectName("auth_wizard_input")
        self._name.setPlaceholderText("e.g. Ahmed Ben Ali")
        fl.addWidget(self._name)

        pwd1_label = QLabel("Password")
        pwd1_label.setObjectName("form_label")
        fl.addWidget(pwd1_label)
        self._pwd1 = QLineEdit()
        self._pwd1.setObjectName("auth_wizard_input")
        self._pwd1.setPlaceholderText("Password")
        self._pwd1.setEchoMode(QLineEdit.EchoMode.Password)
        fl.addWidget(self._pwd1)

        pwd2_label = QLabel("Confirm Password")
        pwd2_label.setObjectName("form_label")
        fl.addWidget(pwd2_label)
        self._pwd2 = QLineEdit()
        self._pwd2.setObjectName("auth_wizard_input")
        self._pwd2.setPlaceholderText("Confirm password")
        self._pwd2.setEchoMode(QLineEdit.EchoMode.Password)
        fl.addWidget(self._pwd2)

        self._error = QLabel("")
        self._error.setObjectName("form_hint_error")
        self._error.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._error.setVisible(False)
        fl.addWidget(self._error)

        fl.addStretch(1)

        from ui.widgets.action_buttons import Btn
        btn = Btn("Finish Setup", "fa5s.check", "primary", size=42)
        btn.clicked.connect(self._finish)
        self._name.returnPressed.connect(self._finish)
        self._pwd1.returnPressed.connect(self._finish)
        self._pwd2.returnPressed.connect(self._finish)
        fl.addWidget(btn, alignment=Qt.AlignmentFlag.AlignCenter)

        cl.addWidget(form_card)

        root.addWidget(content)

    def _finish(self):
        name = self._name.text().strip()
        pwd1 = self._pwd1.text()
        pwd2 = self._pwd2.text()

        if len(name) < 2:
            self._error.setText("Name must be at least 2 characters.")
            self._error.setVisible(True)
            return

        if len(pwd1) < 4:
            self._error.setText("Password must be at least 4 characters.")
            self._error.setVisible(True)
            return

        if pwd1 != pwd2:
            self._error.setText("Passwords don't match.")
            self._error.setVisible(True)
            return

        self.finished_setup.emit({
            "full_name": name,
            "role": "owner",
            "auth_mode": "password",
            "auth_value": pwd1,
            "is_active": True,
        })
        self.accept()


if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    import sys
    app = QApplication(sys.argv)
    dlg = FirstRunSingleForm()
    dlg.finished_setup.connect(lambda d: print("✅", d))
    dlg.exec()
    sys.exit(app.exec())

