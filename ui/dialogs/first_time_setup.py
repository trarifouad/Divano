"""
first_run_wizard.py
-------------------
Shown ONCE on first launch when no users exist in the database.
Creates the owner account (name + auth mode + PIN/password).

Wiring in main_window.py:
    users = fetch_users()           # GET /api/users
    if not users:
        wizard = FirstRunWizard()
        wizard.finished.connect(self._after_first_run)
        wizard.exec()
"""

from __future__ import annotations

import qtawesome as qta
from PyQt6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QLineEdit, QPushButton, QButtonGroup, QRadioButton, QStackedWidget,
)
from PyQt6.QtCore import Qt, pyqtSignal


# ─────────────────────────────────────────────────────────────
#  STEP INDICATOR
# ─────────────────────────────────────────────────────────────

class _StepIndicator(QWidget):
    """Simple numbered step dots: ① ─── ② ─── ③"""

    def __init__(self, steps: list[str], parent=None):
        super().__init__(parent)
        self._labels = steps
        self._current = 0

        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._dots:  list[QLabel] = []
        self._lines: list[QFrame] = []

        for i, label in enumerate(steps):
            col = QWidget()
            col.setObjectName("auth_step_col")
            cl = QVBoxLayout(col)
            cl.setContentsMargins(0, 0, 0, 0)
            cl.setSpacing(4)
            cl.setAlignment(Qt.AlignmentFlag.AlignCenter)

            dot = QLabel(str(i + 1))
            dot.setObjectName("auth_step_dot_inactive")
            dot.setFixedSize(28, 28)
            dot.setAlignment(Qt.AlignmentFlag.AlignCenter)
            cl.addWidget(dot, alignment=Qt.AlignmentFlag.AlignCenter)

            step_lbl = QLabel(label)
            step_lbl.setObjectName("auth_step_label")
            step_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            cl.addWidget(step_lbl)

            self._dots.append(dot)
            lay.addWidget(col)

            if i < len(steps) - 1:
                line = QFrame()
                line.setObjectName("auth_step_line")
                line.setFrameShape(QFrame.Shape.HLine)
                line.setFixedWidth(48)
                line.setFixedHeight(2)
                lay.addWidget(line,
                              alignment=Qt.AlignmentFlag.AlignVCenter)
                self._lines.append(line)

        self._refresh()

    def set_step(self, index: int) -> None:
        self._current = index
        self._refresh()

    def _refresh(self):
        for i, dot in enumerate(self._dots):
            if i < self._current:
                dot.setObjectName("auth_step_dot_done")
            elif i == self._current:
                dot.setObjectName("auth_step_dot_active")
            else:
                dot.setObjectName("auth_step_dot_inactive")
            dot.style().unpolish(dot)
            dot.style().polish(dot)


# ─────────────────────────────────────────────────────────────
#  SHARED FIELD HELPER
# ─────────────────────────────────────────────────────────────

def _input(placeholder: str, echo=QLineEdit.EchoMode.Normal,
           height: int = 44) -> QLineEdit:
    field = QLineEdit()
    field.setObjectName("auth_wizard_input")
    field.setPlaceholderText(placeholder)
    field.setEchoMode(echo)
    field.setFixedHeight(height)
    return field


def _section_label(text: str) -> QLabel:
    lbl = QLabel(text)
    lbl.setObjectName("auth_section_label")
    return lbl


# ─────────────────────────────────────────────────────────────
#  STEP 1: Welcome
# ─────────────────────────────────────────────────────────────

class _Step1Welcome(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(16)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        icon_lbl = QLabel()
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl.setPixmap(
            qta.icon("fa5s.store", color="#1C2C55").pixmap(52, 52))
        lay.addWidget(icon_lbl)

        title = QLabel("Welcome!")
        title.setObjectName("auth_wizard_title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(title)

        body = QLabel(
            "This looks like your first time running the app.\n"
            "Let's create your owner account in a few quick steps.")
        body.setObjectName("auth_wizard_body")
        body.setAlignment(Qt.AlignmentFlag.AlignCenter)
        body.setWordWrap(True)
        lay.addWidget(body)


# ─────────────────────────────────────────────────────────────
#  STEP 2: Name
# ─────────────────────────────────────────────────────────────

class _Step2Name(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)

        lay.addWidget(_section_label("Your name"))
        self.name_field = _input("e.g. Ahmed")
        lay.addWidget(self.name_field)

        hint = QLabel("This will be shown when you create reservations.")
        hint.setObjectName("form_hint")
        hint.setWordWrap(True)
        lay.addWidget(hint)
        lay.addStretch()

    def value(self) -> str:
        return self.name_field.text().strip()

    def is_valid(self) -> bool:
        return len(self.value()) >= 2


# ─────────────────────────────────────────────────────────────
#  STEP 3: Auth mode + credential
# ─────────────────────────────────────────────────────────────

class _Step3Auth(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)

        lay.addWidget(_section_label("Choose how you want to log in"))

        # Radio buttons: PIN / Password
        radio_row = QWidget()
        rr = QHBoxLayout(radio_row)
        rr.setContentsMargins(0, 0, 0, 0)
        rr.setSpacing(20)

        self._pin_radio = QRadioButton("4-digit PIN")
        self._pin_radio.setObjectName("auth_radio")
        self._pin_radio.setChecked(True)

        self._pwd_radio = QRadioButton("Password")
        self._pwd_radio.setObjectName("auth_radio")

        group = QButtonGroup(self)
        group.addButton(self._pin_radio)
        group.addButton(self._pwd_radio)

        rr.addWidget(self._pin_radio)
        rr.addWidget(self._pwd_radio)
        rr.addStretch()
        lay.addWidget(radio_row)

        # Stacked: PIN fields or password fields
        self._stack = QStackedWidget()
        lay.addWidget(self._stack)

        # PIN page
        pin_w = QWidget()
        pin_lay = QVBoxLayout(pin_w)
        pin_lay.setContentsMargins(0, 0, 0, 0)
        pin_lay.setSpacing(10)
        pin_lay.addWidget(_section_label("Enter a 4-digit PIN"))
        self._pin1 = _input("PIN", echo=QLineEdit.EchoMode.Password)
        self._pin1.setMaxLength(4)
        pin_lay.addWidget(self._pin1)
        pin_lay.addWidget(_section_label("Confirm PIN"))
        self._pin2 = _input("Confirm PIN", echo=QLineEdit.EchoMode.Password)
        self._pin2.setMaxLength(4)
        pin_lay.addWidget(self._pin2)
        pin_lay.addStretch()
        self._stack.addWidget(pin_w)

        # Password page
        pwd_w = QWidget()
        pwd_lay = QVBoxLayout(pwd_w)
        pwd_lay.setContentsMargins(0, 0, 0, 0)
        pwd_lay.setSpacing(10)
        pwd_lay.addWidget(_section_label("Enter a password"))
        self._pwd1 = _input("Password", echo=QLineEdit.EchoMode.Password)
        pwd_lay.addWidget(self._pwd1)
        pwd_lay.addWidget(_section_label("Confirm password"))
        self._pwd2 = _input("Confirm password", echo=QLineEdit.EchoMode.Password)
        pwd_lay.addWidget(self._pwd2)
        pwd_lay.addStretch()
        self._stack.addWidget(pwd_w)

        self._pin_radio.toggled.connect(
            lambda checked: self._stack.setCurrentIndex(0 if checked else 1))

        lay.addStretch()

    def auth_mode(self) -> str:
        return "pin" if self._pin_radio.isChecked() else "password"

    def auth_value(self) -> str:
        if self._pin_radio.isChecked():
            return self._pin1.text().strip()
        return self._pwd1.text().strip()

    def is_valid(self) -> tuple[bool, str]:
        if self._pin_radio.isChecked():
            v1, v2 = self._pin1.text(), self._pin2.text()
            if not v1.isdigit() or len(v1) != 4:
                return False, "PIN must be exactly 4 digits."
            if v1 != v2:
                return False, "PINs do not match."
        else:
            v1, v2 = self._pwd1.text(), self._pwd2.text()
            if len(v1) < 4:
                return False, "Password must be at least 4 characters."
            if v1 != v2:
                return False, "Passwords do not match."
        return True, ""


# ─────────────────────────────────────────────────────────────
#  FIRST RUN WIZARD DIALOG
# ─────────────────────────────────────────────────────────────

class FirstRunWizard(QDialog):
    """
    Modal dialog — call .exec() on startup if no users exist.
    On finish emits finished_setup(user_data_dict).
    The caller should POST this data to /api/users.
    """
    finished_setup = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Setup — Create Owner Account")
        self.setWindowFlags(
            Qt.WindowType.Dialog |
            Qt.WindowType.WindowTitleHint)          # no close button (mandatory)
        self.setModal(True)
        self.setFixedSize(460, 500)
        self._step = 0
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Header strip ──────────────────────────────────────
        header = QFrame()
        header.setObjectName("auth_wizard_header")
        header.setFixedHeight(64)
        hl = QHBoxLayout(header)
        hl.setContentsMargins(24, 0, 24, 0)
        hl.setSpacing(12)

        ico = QLabel()
        ico.setPixmap(qta.icon("fa5s.user-shield",
                               color="#1C2C55").pixmap(20, 20))
        hl.addWidget(ico)

        htitle = QLabel("Account Setup")
        htitle.setObjectName("section_title")
        hl.addWidget(htitle)
        hl.addStretch()

        root.addWidget(header)

        # ── Step indicator ────────────────────────────────────
        self._step_ind = _StepIndicator(["Welcome", "Name", "Security"])
        ind_wrap = QWidget()
        ind_wrap.setObjectName("auth_wizard_step_wrap")
        iw = QVBoxLayout(ind_wrap)
        iw.setContentsMargins(24, 16, 24, 16)
        iw.addWidget(self._step_ind)
        root.addWidget(ind_wrap)

        # ── Step pages ────────────────────────────────────────
        self._stack = QStackedWidget()
        self._stack.setObjectName("auth_wizard_stack")

        self._s1 = _Step1Welcome()
        self._s2 = _Step2Name()
        self._s3 = _Step3Auth()

        for step in (self._s1, self._s2, self._s3):
            wrap = QWidget()
            wrap.setObjectName("auth_wizard_page")
            wl = QVBoxLayout(wrap)
            wl.setContentsMargins(28, 8, 28, 8)
            wl.addWidget(step)
            self._stack.addWidget(wrap)

        root.addWidget(self._stack, 1)

        # ── Error label ───────────────────────────────────────
        self._err = QLabel("")
        self._err.setObjectName("form_hint_error")
        self._err.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._err.setVisible(False)
        err_wrap = QWidget()
        ew = QVBoxLayout(err_wrap)
        ew.setContentsMargins(24, 0, 24, 4)
        ew.addWidget(self._err)
        root.addWidget(err_wrap)

        # ── Footer buttons ────────────────────────────────────
        footer = QFrame()
        footer.setObjectName("detail_footer")
        footer.setFixedHeight(58)
        fl = QHBoxLayout(footer)
        fl.setContentsMargins(24, 0, 24, 0)
        fl.setSpacing(10)

        self._back_btn = QPushButton("← Back")
        self._back_btn.setObjectName("auth_wizard_back_btn")
        self._back_btn.setFixedHeight(40)
        self._back_btn.setVisible(False)
        self._back_btn.clicked.connect(self._go_back)
        fl.addWidget(self._back_btn)

        fl.addStretch()

        self._next_btn = QPushButton("Next →")
        self._next_btn.setObjectName("auth_wizard_next_btn")
        self._next_btn.setFixedHeight(40)
        self._next_btn.setFixedWidth(120)
        self._next_btn.clicked.connect(self._go_next)
        fl.addWidget(self._next_btn)

        root.addWidget(footer)

    # ── Navigation ─────────────────────────────────────────────

    def _go_next(self):
        self._err.setVisible(False)

        if self._step == 0:
            self._step = 1

        elif self._step == 1:
            if not self._s2.is_valid():
                self._err.setText("Please enter a name (at least 2 characters).")
                self._err.setVisible(True)
                return
            self._step = 2

        elif self._step == 2:
            ok, msg = self._s3.is_valid()
            if not ok:
                self._err.setText(msg)
                self._err.setVisible(True)
                return
            # Done — emit result
            self.finished_setup.emit({
                "full_name":  self._s2.value(),
                "role":       "owner",
                "auth_mode":  self._s3.auth_mode(),
                "auth_value": self._s3.auth_value(),
                "is_active":  True,
            })
            self.accept()
            return

        self._stack.setCurrentIndex(self._step)
        self._step_ind.set_step(self._step)
        self._back_btn.setVisible(self._step > 0)
        self._next_btn.setText(
            "Finish" if self._step == 2 else "Next →")

    def _go_back(self):
        self._err.setVisible(False)
        self._step = max(0, self._step - 1)
        self._stack.setCurrentIndex(self._step)
        self._step_ind.set_step(self._step)
        self._back_btn.setVisible(self._step > 0)
        self._next_btn.setText(
            "Finish" if self._step == 2 else "Next →")