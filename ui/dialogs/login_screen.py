"""
login_screen.py
---------------
Full-screen login window.

Layout:
    ┌─────────────────────────────────────────────────────────┐
    │                                                         │
    │               🏛  Costume Rental                        │
    │                  Management System                      │
    │                                                         │
    │   ┌────────┐  ┌────────┐  ┌────────┐  ┌────────┐       │
    │   │  👤    │  │  👤    │  │  👤    │  │   ＋   │       │
    │   │ Ahmed  │  │  Sara  │  │ Karim  │  │  Add   │       │
    │   │ Owner  │  │  Emp.  │  │  Emp.  │  │Employee│       │
    │   └────────┘  └────────┘  └────────┘  └────────┘       │
    │                                                         │
    │              ● ● ● ●   ← PIN dots                       │
    │          Type your PIN on keyboard                      │
    │                                                         │
    │   or password field + Enter button (password mode)      │
    │                                                         │
    └─────────────────────────────────────────────────────────┘

Signals:
    login_success(user_dict)  — emitted when auth passes

Wiring in main_window.py:
    self._login = LoginScreen()
    self._login.login_success.connect(self._on_login)
    self._login.show()
"""

from __future__ import annotations

import qtawesome as qta
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QLineEdit, QPushButton, QScrollArea, QSizePolicy,
    QGridLayout, QDialog, QComboBox, QRadioButton, QButtonGroup,
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QFont, QKeyEvent

from ui.components.session import Session
from ui.widgets.action_buttons import Btn


# ─────────────────────────────────────────────────────────────
#  SAMPLE / STUB DATA
#  Replace these calls with real API/DB calls when ready.
# ─────────────────────────────────────────────────────────────

_STUB_USERS: list[dict] = [
    {"user_id": 1, "full_name": "Ahmed",  "role": "owner",    "auth_mode": "pin",      "auth_value": "1234"},
    {"user_id": 2, "full_name": "Sara",   "role": "employee", "auth_mode": "password",  "auth_value": "sara123"},
    {"user_id": 3, "full_name": "Karim",  "role": "employee", "auth_mode": "pin",      "auth_value": "0000"},
]


def get_users() -> list[dict]:
    """Return the current user list (stub)."""
    return list(_STUB_USERS)


def get_owners() -> list[dict]:
    """Return only owner users."""
    return [u for u in _STUB_USERS if u["role"] == "owner"]


def add_user(user_data: dict) -> None:
    """Append a new user to the stub list (assigns next user_id)."""
    next_id = max((u["user_id"] for u in _STUB_USERS), default=0) + 1
    user_data["user_id"] = next_id
    _STUB_USERS.append(user_data)


def remove_user(user_id: int) -> bool:
    """Remove a user by user_id. Returns True if removed."""
    for i, u in enumerate(_STUB_USERS):
        if u["user_id"] == user_id:
            _STUB_USERS.pop(i)
            return True
    return False


def get_employees() -> list[dict]:
    """Return only employee users."""
    return [u for u in _STUB_USERS if u["role"] == "employee"]


def _verify(user: dict, entered: str) -> bool:
    """Plain-text match — replace with hashed comparison when backend is ready."""
    return user["auth_value"] == entered


# ─────────────────────────────────────────────────────────────
#  USER CARD
# ─────────────────────────────────────────────────────────────

class _UserCard(QPushButton):
    """
    Clickable card showing avatar icon + name + role badge.
    Selected state handled via setChecked().
    Uses #auth_user_card and #auth_user_card:checked from QSS.
    """

    def __init__(self, user: dict, parent=None):
        super().__init__(parent)
        self._user = user
        self.setCheckable(True)
        self.setObjectName("auth_user_card")
        self.setFixedSize(120, 130)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 16, 12, 12)
        lay.setSpacing(8)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Avatar icon
        icon_lbl = QLabel()
        icon_lbl.setObjectName("auth_avatar")
        icon_lbl.setFixedSize(44, 44)
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ic_name = "fa5s.user-tie" if user["role"] == "owner" else "fa5s.user"
        icon_lbl.setPixmap(qta.icon(ic_name, color="#1C2C55").pixmap(22, 22))
        lay.addWidget(icon_lbl, alignment=Qt.AlignmentFlag.AlignCenter)

        # Name
        name_lbl = QLabel(user["full_name"])
        name_lbl.setObjectName("auth_user_name")
        name_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name_lbl.setWordWrap(True)
        lay.addWidget(name_lbl)

        # Role badge
        role_text = "Owner" if user["role"] == "owner" else "Employee"
        role_lbl = QLabel(role_text)
        role_lbl.setObjectName(
            "auth_role_owner" if user["role"] == "owner" else "auth_role_employee")
        role_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(role_lbl, alignment=Qt.AlignmentFlag.AlignCenter)

    @property
    def user(self) -> dict:
        return self._user


# ─────────────────────────────────────────────────────────────
#  PIN DOTS DISPLAY
# ─────────────────────────────────────────────────────────────

class _PinDots(QWidget):
    """4 dots that fill as the user types their PIN."""

    MAX = 4

    def __init__(self, parent=None):
        super().__init__(parent)
        self._count = 0
        self.setFixedHeight(20)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(14)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._dots: list[QLabel] = []
        for _ in range(self.MAX):
            dot = QLabel("○")
            dot.setObjectName("auth_pin_dot_empty")
            dot.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lay.addWidget(dot)
            self._dots.append(dot)

    def set_length(self, n: int) -> None:
        self._count = max(0, min(n, self.MAX))
        for i, dot in enumerate(self._dots):
            if i < self._count:
                dot.setText("●")
                dot.setObjectName("auth_pin_dot_filled")
            else:
                dot.setText("○")
                dot.setObjectName("auth_pin_dot_empty")
            # Force QSS refresh
            dot.style().unpolish(dot)
            dot.style().polish(dot)


# ─────────────────────────────────────────────────────────────
#  PASSWORD INPUT
# ─────────────────────────────────────────────────────────────

class _PasswordInput(QWidget):
    """Password QLineEdit + Enter button."""
    submitted = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(10)

        self._field = QLineEdit()
        self._field.setObjectName("auth_password_input")
        self._field.setEchoMode(QLineEdit.EchoMode.Password)
        self._field.setPlaceholderText("Enter password…")
        self._field.setFixedHeight(44)
        self._field.returnPressed.connect(self._submit)
        lay.addWidget(self._field)

        enter_btn = QPushButton("  Enter")
        enter_btn.setObjectName("auth_enter_btn")
        enter_btn.setIcon(qta.icon("fa5s.arrow-right", color="white"))
        enter_btn.setFixedHeight(44)
        enter_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        enter_btn.clicked.connect(self._submit)
        lay.addWidget(enter_btn)

    def _submit(self):
        val = self._field.text()
        if val:
            self.submitted.emit(val)

    def clear(self) -> None:
        self._field.clear()

    def focus(self) -> None:
        self._field.setFocus()


# ─────────────────────────────────────────────────────────────
#  EMPLOYEE MANAGEMENT DIALOG  (Owner-only)
# ─────────────────────────────────────────────────────────────

class _EmployeeManagementDialog(QDialog):
    """
    Simple dialog to manage employees with two options:
      - Add Employee
      - Remove Employee
    """
    action_completed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Manage Employees")
        self.setObjectName("auth_manage_dlg")
        self.setFixedSize(520, 380)
        self.setWindowModality(Qt.WindowModality.ApplicationModal)
        self._parent_window = parent
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(32, 32, 32, 32)
        root.setSpacing(12)

        # Title
        title = QLabel("Manage Employees")
        title.setObjectName("auth_dlg_title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(title)

        desc = QLabel("Choose an action to manage your employee accounts")
        desc.setObjectName("auth_dlg_desc")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setWordWrap(True)
        root.addWidget(desc)

        root.addSpacing(12)

        # Add Employee button
        add_btn = Btn("Add Employee", "fa5s.user-plus", "primary", outline=True, size=48)
        add_btn.clicked.connect(self._add_employee)
        root.addWidget(add_btn)

        root.addSpacing(8)

        # Remove Employee button
        remove_btn = Btn("Remove Employee", "fa5s.user-minus", "danger", outline=True, size=48)
        remove_btn.clicked.connect(self._remove_employee)
        root.addWidget(remove_btn)

        root.addStretch()

        # Close button
        close_btn = Btn("Close", "fa5s.times", "secondary", size=40)
        close_btn.clicked.connect(self.close)
        root.addWidget(close_btn)

    def _add_employee(self):
        """Open Add Employee dialog."""
        self.close()
        dlg = _AddEmployeeDialog(self._parent_window)
        dlg.employee_added.connect(self.action_completed.emit)
        dlg.exec()

    def _remove_employee(self):
        """Open Remove Employee dialog."""
        self.close()
        dlg = _RemoveEmployeeDialog(self._parent_window)
        dlg.employee_removed.connect(self.action_completed.emit)
        dlg.exec()


# ─────────────────────────────────────────────────────────────
#  ADD EMPLOYEE DIALOG  (Owner-only)
# ─────────────────────────────────────────────────────────────

class _AddEmployeeDialog(QDialog):
    """
    Two-step dialog:
      Step 1  –  Owner authenticates (PIN via keyboard / password)
      Step 2  –  Fill employee details (name, auth mode, auth value)
    """
    employee_added = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add New Employee")
        self.setObjectName("auth_add_dlg")
        self.setFixedSize(400, 440)
        self.setWindowModality(Qt.WindowModality.ApplicationModal)
        self._owner_user: dict | None = None
        self._owner_pin = ""
        self._step = 1
        self._build_ui()

    # ── UI ─────────────────────────────────────────────────────

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 28, 28, 28)
        root.setSpacing(16)

        # ── Step 1: Owner auth ──────────────────────────────────
        self._step1 = QWidget()
        s1 = QVBoxLayout(self._step1)
        s1.setContentsMargins(0, 0, 0, 0)
        s1.setSpacing(12)

        s1_title = QLabel("Owner Authentication")
        s1_title.setObjectName("auth_dlg_title")
        s1_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        s1.addWidget(s1_title)

        s1_desc = QLabel("Only owners can add employees.\nPlease verify your identity.")
        s1_desc.setObjectName("auth_dlg_desc")
        s1_desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        s1_desc.setWordWrap(True)
        s1.addWidget(s1_desc)
        s1.addSpacing(8)

        # Owner selector (if multiple owners)
        owners = get_owners()
        if len(owners) > 1:
            owner_lbl = QLabel("Select owner:")
            owner_lbl.setObjectName("auth_dlg_label")
            s1.addWidget(owner_lbl)
            self._owner_combo = QComboBox()
            self._owner_combo.setObjectName("auth_dlg_combo")
            self._owner_combo.setFixedHeight(40)
            for o in owners:
                self._owner_combo.addItem(o["full_name"], o)
            s1.addWidget(self._owner_combo)
        else:
            self._owner_combo = None
            if owners:
                self._owner_user = owners[0]
                lbl = QLabel(f"Owner: {owners[0]['full_name']}")
                lbl.setObjectName("auth_dlg_label")
                lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                s1.addWidget(lbl)

        # PIN dots (for pin-mode owner)
        self._dlg_pin_dots = _PinDots()
        s1.addWidget(self._dlg_pin_dots, alignment=Qt.AlignmentFlag.AlignCenter)

        self._dlg_pin_hint = QLabel("Type your 4-digit PIN")
        self._dlg_pin_hint.setObjectName("auth_pin_hint")
        self._dlg_pin_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        s1.addWidget(self._dlg_pin_hint)

        # Password field (for password-mode owner)
        self._dlg_pwd_field = QLineEdit()
        self._dlg_pwd_field.setObjectName("auth_password_input")
        self._dlg_pwd_field.setEchoMode(QLineEdit.EchoMode.Password)
        self._dlg_pwd_field.setPlaceholderText("Enter owner password…")
        self._dlg_pwd_field.setFixedHeight(44)
        self._dlg_pwd_field.returnPressed.connect(self._verify_owner)
        s1.addWidget(self._dlg_pwd_field)

        self._dlg_auth_error = QLabel("")
        self._dlg_auth_error.setObjectName("auth_error")
        self._dlg_auth_error.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._dlg_auth_error.setVisible(False)
        s1.addWidget(self._dlg_auth_error)

        s1.addStretch()

        verify_btn = QPushButton("  Verify")
        verify_btn.setObjectName("auth_enter_btn")
        verify_btn.setIcon(qta.icon("fa5s.check", color="white"))
        verify_btn.setFixedHeight(44)
        verify_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        verify_btn.clicked.connect(self._verify_owner)
        s1.addWidget(verify_btn)

        root.addWidget(self._step1)

        # ── Step 2: Employee form ───────────────────────────────
        self._step2 = QWidget()
        self._step2.setVisible(False)
        s2 = QVBoxLayout(self._step2)
        s2.setContentsMargins(0, 0, 0, 0)
        s2.setSpacing(12)

        s2_title = QLabel("New Employee")
        s2_title.setObjectName("auth_dlg_title")
        s2_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        s2.addWidget(s2_title)
        s2.addSpacing(4)

        # Name
        name_lbl = QLabel("Full Name")
        name_lbl.setObjectName("auth_dlg_label")
        s2.addWidget(name_lbl)

        self._name_input = QLineEdit()
        self._name_input.setObjectName("auth_password_input")
        self._name_input.setPlaceholderText("Employee name…")
        self._name_input.setFixedHeight(44)
        s2.addWidget(self._name_input)

        # Auth mode
        mode_lbl = QLabel("Authentication Mode")
        mode_lbl.setObjectName("auth_dlg_label")
        s2.addWidget(mode_lbl)

        mode_row = QHBoxLayout()
        mode_row.setSpacing(16)
        self._mode_group = QButtonGroup(self)
        self._pin_radio = QRadioButton("PIN (4 digits)")
        self._pin_radio.setObjectName("auth_radio")
        self._pin_radio.setChecked(True)
        self._pwd_radio = QRadioButton("Password")
        self._pwd_radio.setObjectName("auth_radio")
        self._mode_group.addButton(self._pin_radio, 0)
        self._mode_group.addButton(self._pwd_radio, 1)
        mode_row.addWidget(self._pin_radio)
        mode_row.addWidget(self._pwd_radio)
        s2.addLayout(mode_row)

        # Auth value
        value_lbl = QLabel("PIN / Password")
        value_lbl.setObjectName("auth_dlg_label")
        s2.addWidget(value_lbl)

        self._value_input = QLineEdit()
        self._value_input.setObjectName("auth_password_input")
        self._value_input.setPlaceholderText("4-digit PIN or password…")
        self._value_input.setFixedHeight(44)
        s2.addWidget(self._value_input)

        self._form_error = QLabel("")
        self._form_error.setObjectName("auth_error")
        self._form_error.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._form_error.setVisible(False)
        s2.addWidget(self._form_error)

        s2.addStretch()

        save_btn = QPushButton("  Add Employee")
        save_btn.setObjectName("auth_enter_btn")
        save_btn.setIcon(qta.icon("fa5s.user-plus", color="white"))
        save_btn.setFixedHeight(44)
        save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        save_btn.clicked.connect(self._save_employee)
        s2.addWidget(save_btn)

        root.addWidget(self._step2)

        # Show correct auth widgets for the current owner
        self._refresh_owner_auth_widgets()

    # ── Owner auth helpers ─────────────────────────────────────

    def _current_owner(self) -> dict | None:
        if self._owner_combo is not None:
            return self._owner_combo.currentData()
        return self._owner_user

    def _refresh_owner_auth_widgets(self):
        owner = self._current_owner()
        if owner and owner["auth_mode"] == "pin":
            self._dlg_pin_dots.setVisible(True)
            self._dlg_pin_hint.setVisible(True)
            self._dlg_pwd_field.setVisible(False)
        else:
            self._dlg_pin_dots.setVisible(False)
            self._dlg_pin_hint.setVisible(False)
            self._dlg_pwd_field.setVisible(True)
            self._dlg_pwd_field.setFocus()

        if self._owner_combo is not None:
            try:
                self._owner_combo.currentIndexChanged.disconnect()
            except TypeError:
                pass
            self._owner_combo.currentIndexChanged.connect(
                lambda: self._refresh_owner_auth_widgets())

    def _verify_owner(self):
        owner = self._current_owner()
        if owner is None:
            return

        if owner["auth_mode"] == "pin":
            entered = self._owner_pin
        else:
            entered = self._dlg_pwd_field.text()

        if not entered:
            self._dlg_auth_error.setText("Please enter your PIN or password.")
            self._dlg_auth_error.setVisible(True)
            return

        if _verify(owner, entered):
            # Go to step 2
            self._step = 2
            self._step1.setVisible(False)
            self._step2.setVisible(True)
            self._name_input.setFocus()
        else:
            self._owner_pin = ""
            self._dlg_pin_dots.set_length(0)
            self._dlg_pwd_field.clear()
            self._dlg_auth_error.setText("Incorrect. Try again.")
            self._dlg_auth_error.setVisible(True)

    # ── Save ───────────────────────────────────────────────────

    def _save_employee(self):
        name = self._name_input.text().strip()
        if not name:
            self._form_error.setText("Name is required.")
            self._form_error.setVisible(True)
            return

        is_pin = self._pin_radio.isChecked()
        value = self._value_input.text().strip()

        if is_pin:
            if not value.isdigit() or len(value) != 4:
                self._form_error.setText("PIN must be exactly 4 digits.")
                self._form_error.setVisible(True)
                return

        if not value:
            self._form_error.setText("PIN or password is required.")
            self._form_error.setVisible(True)
            return

        add_user({
            "full_name": name,
            "role": "employee",
            "auth_mode": "pin" if is_pin else "password",
            "auth_value": value,
        })
        self.employee_added.emit()
        self.accept()

    # ── Keyboard for PIN in dialog ─────────────────────────────

    def keyPressEvent(self, event: QKeyEvent):
        if self._step != 1:
            super().keyPressEvent(event)
            return

        owner = self._current_owner()
        if owner is None or owner["auth_mode"] != "pin":
            super().keyPressEvent(event)
            return

        text = event.text()
        key = event.key()

        if text.isdigit() and len(self._owner_pin) < 4:
            self._owner_pin += text
            self._dlg_pin_dots.set_length(len(self._owner_pin))
            self._dlg_auth_error.setVisible(False)
            if len(self._owner_pin) == 4:
                self._verify_owner()
        elif key in (Qt.Key.Key_Backspace, Qt.Key.Key_Delete):
            self._owner_pin = self._owner_pin[:-1]
            self._dlg_pin_dots.set_length(len(self._owner_pin))
        elif key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if len(self._owner_pin) == 4:
                self._verify_owner()
        else:
            super().keyPressEvent(event)


# ─────────────────────────────────────────────────────────────
#  REMOVE EMPLOYEE DIALOG  (Owner-only)
# ─────────────────────────────────────────────────────────────

class _RemoveEmployeeDialog(QDialog):
    """
    Two-step dialog:
      Step 1  –  Owner authenticates (PIN via keyboard / password)
      Step 2  –  Select employee to remove + confirm
    """
    employee_removed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Remove Employee")
        self.setObjectName("auth_add_dlg")
        self.setFixedSize(400, 440)
        self.setWindowModality(Qt.WindowModality.ApplicationModal)
        self._owner_user: dict | None = None
        self._owner_pin = ""
        self._step = 1
        self._build_ui()

    # ── UI ─────────────────────────────────────────────────────

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 28, 28, 28)
        root.setSpacing(16)

        # ── Step 1: Owner auth ──────────────────────────────────
        self._step1 = QWidget()
        s1 = QVBoxLayout(self._step1)
        s1.setContentsMargins(0, 0, 0, 0)
        s1.setSpacing(12)

        s1_title = QLabel("Owner Authentication")
        s1_title.setObjectName("auth_dlg_title")
        s1_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        s1.addWidget(s1_title)

        s1_desc = QLabel("Only owners can remove employees.\nPlease verify your identity.")
        s1_desc.setObjectName("auth_dlg_desc")
        s1_desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        s1_desc.setWordWrap(True)
        s1.addWidget(s1_desc)
        s1.addSpacing(8)

        # Owner selector (if multiple owners)
        owners = get_owners()
        if len(owners) > 1:
            owner_lbl = QLabel("Select owner:")
            owner_lbl.setObjectName("auth_dlg_label")
            s1.addWidget(owner_lbl)
            self._owner_combo = QComboBox()
            self._owner_combo.setObjectName("auth_dlg_combo")
            self._owner_combo.setFixedHeight(40)
            for o in owners:
                self._owner_combo.addItem(o["full_name"], o)
            s1.addWidget(self._owner_combo)
        else:
            self._owner_combo = None
            if owners:
                self._owner_user = owners[0]
                lbl = QLabel(f"Owner: {owners[0]['full_name']}")
                lbl.setObjectName("auth_dlg_label")
                lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                s1.addWidget(lbl)

        # PIN dots (for pin-mode owner)
        self._dlg_pin_dots = _PinDots()
        s1.addWidget(self._dlg_pin_dots, alignment=Qt.AlignmentFlag.AlignCenter)

        self._dlg_pin_hint = QLabel("Type your 4-digit PIN")
        self._dlg_pin_hint.setObjectName("auth_pin_hint")
        self._dlg_pin_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        s1.addWidget(self._dlg_pin_hint)

        # Password field (for password-mode owner)
        self._dlg_pwd_field = QLineEdit()
        self._dlg_pwd_field.setObjectName("auth_password_input")
        self._dlg_pwd_field.setEchoMode(QLineEdit.EchoMode.Password)
        self._dlg_pwd_field.setPlaceholderText("Enter owner password…")
        self._dlg_pwd_field.setFixedHeight(44)
        self._dlg_pwd_field.returnPressed.connect(self._verify_owner)
        s1.addWidget(self._dlg_pwd_field)

        self._dlg_auth_error = QLabel("")
        self._dlg_auth_error.setObjectName("auth_error")
        self._dlg_auth_error.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._dlg_auth_error.setVisible(False)
        s1.addWidget(self._dlg_auth_error)

        s1.addStretch()

        verify_btn = QPushButton("  Verify")
        verify_btn.setObjectName("auth_enter_btn")
        verify_btn.setIcon(qta.icon("fa5s.check", color="white"))
        verify_btn.setFixedHeight(44)
        verify_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        verify_btn.clicked.connect(self._verify_owner)
        s1.addWidget(verify_btn)

        root.addWidget(self._step1)

        # ── Step 2: Select employee to remove ───────────────────
        self._step2 = QWidget()
        self._step2.setVisible(False)
        s2 = QVBoxLayout(self._step2)
        s2.setContentsMargins(0, 0, 0, 0)
        s2.setSpacing(12)

        s2_title = QLabel("Remove Employee")
        s2_title.setObjectName("auth_dlg_title")
        s2_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        s2.addWidget(s2_title)
        s2.addSpacing(4)

        sel_lbl = QLabel("Select employee to remove:")
        sel_lbl.setObjectName("auth_dlg_label")
        s2.addWidget(sel_lbl)

        self._emp_combo = QComboBox()
        self._emp_combo.setObjectName("auth_dlg_combo")
        self._emp_combo.setFixedHeight(40)
        s2.addWidget(self._emp_combo)

        # Warning label
        self._warn_lbl = QLabel("")
        self._warn_lbl.setObjectName("auth_dlg_warn")
        self._warn_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._warn_lbl.setWordWrap(True)
        self._warn_lbl.setVisible(False)
        s2.addWidget(self._warn_lbl)

        self._form_error = QLabel("")
        self._form_error.setObjectName("auth_error")
        self._form_error.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._form_error.setVisible(False)
        s2.addWidget(self._form_error)

        s2.addStretch()

        remove_btn = QPushButton("  Remove Employee")
        remove_btn.setObjectName("auth_remove_btn")
        remove_btn.setIcon(qta.icon("fa5s.user-minus", color="white"))
        remove_btn.setFixedHeight(44)
        remove_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        remove_btn.clicked.connect(self._do_remove)
        s2.addWidget(remove_btn)

        root.addWidget(self._step2)

        # Show correct auth widgets for the current owner
        self._refresh_owner_auth_widgets()

    # ── Owner auth helpers ─────────────────────────────────────

    def _current_owner(self) -> dict | None:
        if self._owner_combo is not None:
            return self._owner_combo.currentData()
        return self._owner_user

    def _refresh_owner_auth_widgets(self):
        owner = self._current_owner()
        if owner and owner["auth_mode"] == "pin":
            self._dlg_pin_dots.setVisible(True)
            self._dlg_pin_hint.setVisible(True)
            self._dlg_pwd_field.setVisible(False)
        else:
            self._dlg_pin_dots.setVisible(False)
            self._dlg_pin_hint.setVisible(False)
            self._dlg_pwd_field.setVisible(True)
            self._dlg_pwd_field.setFocus()

        if self._owner_combo is not None:
            try:
                self._owner_combo.currentIndexChanged.disconnect()
            except TypeError:
                pass
            self._owner_combo.currentIndexChanged.connect(
                lambda: self._refresh_owner_auth_widgets())

    def _verify_owner(self):
        owner = self._current_owner()
        if owner is None:
            return

        if owner["auth_mode"] == "pin":
            entered = self._owner_pin
        else:
            entered = self._dlg_pwd_field.text()

        if not entered:
            self._dlg_auth_error.setText("Please enter your PIN or password.")
            self._dlg_auth_error.setVisible(True)
            return

        if _verify(owner, entered):
            # Go to step 2 — populate employee list
            self._step = 2
            self._step1.setVisible(False)
            self._step2.setVisible(True)
            self._populate_employees()
        else:
            self._owner_pin = ""
            self._dlg_pin_dots.set_length(0)
            self._dlg_pwd_field.clear()
            self._dlg_auth_error.setText("Incorrect. Try again.")
            self._dlg_auth_error.setVisible(True)

    def _populate_employees(self):
        self._emp_combo.clear()
        employees = get_employees()
        if not employees:
            self._form_error.setText("No employees to remove.")
            self._form_error.setVisible(True)
            return
        for emp in employees:
            self._emp_combo.addItem(
                f"{emp['full_name']}  ({emp['auth_mode']})", emp)
        self._emp_combo.currentIndexChanged.connect(self._on_emp_selected)
        self._on_emp_selected()

    def _on_emp_selected(self, _index=0):
        emp = self._emp_combo.currentData()
        if emp:
            self._warn_lbl.setText(
                f"This will permanently remove \"{emp['full_name']}\" "
                f"from the system.")
            self._warn_lbl.setVisible(True)

    # ── Remove ─────────────────────────────────────────────────

    def _do_remove(self):
        emp = self._emp_combo.currentData()
        if emp is None:
            self._form_error.setText("No employee selected.")
            self._form_error.setVisible(True)
            return
        remove_user(emp["user_id"])
        self.employee_removed.emit()
        self.accept()

    # ── Keyboard for PIN in dialog ─────────────────────────────

    def keyPressEvent(self, event: QKeyEvent):
        if self._step != 1:
            super().keyPressEvent(event)
            return

        owner = self._current_owner()
        if owner is None or owner["auth_mode"] != "pin":
            super().keyPressEvent(event)
            return

        text = event.text()
        key = event.key()

        if text.isdigit() and len(self._owner_pin) < 4:
            self._owner_pin += text
            self._dlg_pin_dots.set_length(len(self._owner_pin))
            self._dlg_auth_error.setVisible(False)
            if len(self._owner_pin) == 4:
                self._verify_owner()
        elif key in (Qt.Key.Key_Backspace, Qt.Key.Key_Delete):
            self._owner_pin = self._owner_pin[:-1]
            self._dlg_pin_dots.set_length(len(self._owner_pin))
        elif key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if len(self._owner_pin) == 4:
                self._verify_owner()
        else:
            super().keyPressEvent(event)


# ─────────────────────────────────────────────────────────────
#  LOGIN SCREEN
# ─────────────────────────────────────────────────────────────

class LoginScreen(QWidget):
    """
    Full-screen login widget.

    PIN is entered via the physical keyboard (no on-screen numpad).
    Connect login_success to receive the authenticated user dict:
        screen.login_success.connect(lambda u: ...)
    """
    login_success = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("auth_screen")
        self._selected_user: dict | None = None
        self._user_cards:    list[_UserCard] = []
        self._pin_value = ""
        self._add_card: QPushButton | None = None
        self._remove_card: QPushButton | None = None
        self._build_ui()
        self._load_users()
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    # ── Build ──────────────────────────────────────────────────

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Center everything
        root.addStretch(1)

        center = QWidget()
        center.setObjectName("auth_center")
        center_lay = QVBoxLayout(center)
        center_lay.setContentsMargins(48, 48, 48, 48)
        center_lay.setSpacing(0)
        center_lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # ── Logo + title ────────────────────────────────────────
        logo_row = QWidget()
        logo_row.setObjectName("auth_logo_row")
        lr = QHBoxLayout(logo_row)
        lr.setContentsMargins(0, 0, 0, 0)
        lr.setSpacing(14)
        lr.setAlignment(Qt.AlignmentFlag.AlignCenter)

        icon_lbl = QLabel()
        icon_lbl.setObjectName("auth_logo_icon")
        icon_lbl.setPixmap(
            qta.icon("fa5s.store", color="#1C2C55").pixmap(36, 36))
        lr.addWidget(icon_lbl)

        title = QLabel("Costume Rental")
        title.setObjectName("auth_app_title")
        lr.addWidget(title)

        center_lay.addWidget(logo_row)
        center_lay.addSpacing(4)

        subtitle = QLabel("Management System")
        subtitle.setObjectName("auth_app_subtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_lay.addWidget(subtitle)

        center_lay.addSpacing(36)

        # ── Welcome message ─────────────────────────────────────
        welcome_lbl = QLabel("Welcome back 👋")
        welcome_lbl.setObjectName("auth_welcome_label")
        welcome_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_lay.addWidget(welcome_lbl)
        center_lay.addSpacing(8)

        # ── Section label ───────────────────────────────────────
        who_lbl = QLabel("Select an employee")
        who_lbl.setObjectName("auth_section_label")
        who_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_lay.addWidget(who_lbl)
        center_lay.addSpacing(16)

        # ── User cards row (scrollable if many users) ───────────
        self._cards_scroll = QScrollArea()
        self._cards_scroll.setObjectName("auth_cards_scroll")
        self._cards_scroll.setWidgetResizable(True)
        self._cards_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._cards_scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._cards_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._cards_scroll.setFixedHeight(140)

        self._cards_w = QWidget()
        self._cards_w.setObjectName("auth_cards_container")
        self._cards_lay = QHBoxLayout(self._cards_w)
        self._cards_lay.setContentsMargins(0, 4, 0, 4)
        self._cards_lay.setSpacing(12)
        self._cards_lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._cards_scroll.setWidget(self._cards_w)

        center_lay.addWidget(self._cards_scroll)
        center_lay.addSpacing(24)

        # ── Manage Employees button ─────────────────────────────
        self._manage_btn = Btn("Manage Employees", "fa5s.cog", "secondary", size=38)
        self._manage_btn.setStyleSheet("""
            QPushButton {
                background: #FFFFFF;
                color: #495057;
                border: 1.5px solid #CED4DA;
                border-radius: 6px;
                padding: 0 14px;
                font-size: 10pt;
                font-family: Segoe UI;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #F0F2F5;
                color: #343a40;
                border: 1.5px solid #ADB5BD;
            }
            QPushButton:pressed {
                background: #E9ECEF;
                color: #343a40;
                border: 1.5px solid #ADB5BD;
            }
        """)
        self._manage_btn.clicked.connect(self._open_employee_management)
        center_lay.addWidget(self._manage_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        center_lay.addSpacing(24)

        # ── Auth panel (PIN dots or password — swapped dynamically) ──
        self._auth_panel = QFrame()
        self._auth_panel.setObjectName("auth_panel")
        self._auth_panel.setVisible(False)
        self._auth_panel.setFixedWidth(230)
        panel_lay = QVBoxLayout(self._auth_panel)
        panel_lay.setContentsMargins(0, 0, 0, 0)
        panel_lay.setSpacing(8)

        # PIN dots + keyboard hint (no on-screen numpad)
        self._pin_dots = _PinDots()
        panel_lay.addWidget(self._pin_dots, alignment=Qt.AlignmentFlag.AlignCenter)

        self._pin_hint = QLabel("Type your 4-digit PIN")
        self._pin_hint.setObjectName("auth_pin_hint")
        self._pin_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        panel_lay.addWidget(self._pin_hint)

        # Password input
        self._pwd_input = _PasswordInput()
        self._pwd_input.submitted.connect(self._try_login)
        self._pwd_input.setVisible(False)
        panel_lay.addWidget(self._pwd_input)

        center_lay.addWidget(self._auth_panel,
                             alignment=Qt.AlignmentFlag.AlignCenter)

        # ── Error label ─────────────────────────────────────────
        self._error_lbl = QLabel("")
        self._error_lbl.setObjectName("auth_error")
        self._error_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._error_lbl.setVisible(False)
        center_lay.addSpacing(12)
        center_lay.addWidget(self._error_lbl)

        root.addWidget(center, alignment=Qt.AlignmentFlag.AlignCenter)
        root.addStretch(1)

    # ── Data ───────────────────────────────────────────────────

    def _load_users(self):
        """Load users and build cards, plus the Add Employee card."""
        users = get_users()
        for user in users:
            card = _UserCard(user)
            card.clicked.connect(lambda _, c=card: self._select_user(c))
            self._cards_lay.addWidget(card)
            self._user_cards.append(card)

        # "＋ Add Employee" card at the end
        self._add_card = QPushButton()
        self._add_card.setObjectName("auth_add_card")
        self._add_card.setFixedSize(120, 130)
        self._add_card.setCursor(Qt.CursorShape.PointingHandCursor)

        add_lay = QVBoxLayout(self._add_card)
        add_lay.setContentsMargins(12, 16, 12, 12)
        add_lay.setSpacing(8)
        add_lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        plus_icon = QLabel()
        plus_icon.setObjectName("auth_add_icon")
        plus_icon.setFixedSize(44, 44)
        plus_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        plus_icon.setPixmap(
            qta.icon("fa5s.user-plus", color="#6c757d").pixmap(22, 22))
        add_lay.addWidget(plus_icon, alignment=Qt.AlignmentFlag.AlignCenter)

        add_lbl = QLabel("Add\nEmployee")
        add_lbl.setObjectName("auth_add_label")
        add_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        add_lbl.setWordWrap(True)
        add_lay.addWidget(add_lbl)

        self._add_card.clicked.connect(self._open_add_employee)
        self._cards_lay.addWidget(self._add_card)

    def reload_users(self):
        """Clear existing cards and rebuild from the (updated) stub list."""
        # Remove user cards
        for card in self._user_cards:
            self._cards_lay.removeWidget(card)
            card.deleteLater()
        self._user_cards.clear()
        # Remove add card
        if self._add_card is not None:
            self._cards_lay.removeWidget(self._add_card)
            self._add_card.deleteLater()
            self._add_card = None
        self._load_users()

    # ── Interaction ────────────────────────────────────────────

    def _select_user(self, selected: _UserCard):
        """Highlight selected card and show correct auth input."""
        for card in self._user_cards:
            card.setChecked(card is selected)

        self._selected_user = selected.user
        self._error_lbl.setVisible(False)
        self._pin_value = ""
        self._pin_dots.set_length(0)
        self._pwd_input.clear()

        is_pin = self._selected_user["auth_mode"] == "pin"
        self._pin_dots.setVisible(is_pin)
        self._pin_hint.setVisible(is_pin)
        self._pwd_input.setVisible(not is_pin)
        self._auth_panel.setVisible(True)

        if not is_pin:
            self._pwd_input.focus()
        else:
            # Grab focus so keyPressEvent works
            self.setFocus()

    def _try_login(self, value: str):
        """Verify the entered PIN or password."""
        if self._selected_user is None:
            return

        if _verify(self._selected_user, value):
            Session.login(self._selected_user)
            self.login_success.emit(self._selected_user)
        else:
            self._pin_value = ""
            self._pin_dots.set_length(0)
            self._pwd_input.clear()
            self._error_lbl.setText("Incorrect PIN or password. Try again.")
            self._error_lbl.setVisible(True)

    # ── Keyboard PIN input ─────────────────────────────────────

    def keyPressEvent(self, event: QKeyEvent):
        """Capture digit keys for PIN entry when a PIN-mode user is selected."""
        if (self._selected_user is not None
                and self._selected_user["auth_mode"] == "pin"):
            text = event.text()
            key = event.key()

            if text.isdigit() and len(self._pin_value) < 4:
                self._pin_value += text
                self._pin_dots.set_length(len(self._pin_value))
                self._error_lbl.setVisible(False)
                if len(self._pin_value) == 4:
                    self._try_login(self._pin_value)
                return
            elif key in (Qt.Key.Key_Backspace, Qt.Key.Key_Delete):
                self._pin_value = self._pin_value[:-1]
                self._pin_dots.set_length(len(self._pin_value))
                return
            elif key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                if len(self._pin_value) == 4:
                    self._try_login(self._pin_value)
                return

        super().keyPressEvent(event)

    # ── Employee Management ────────────────────────────────────

    def _open_employee_management(self):
        """Open the Employee Management dialog with Add/Remove options."""
        dlg = _EmployeeManagementDialog(self)
        dlg.action_completed.connect(self.reload_users)
        dlg.exec()

    def _open_add_employee(self):
        """Open the Add Employee dialog (requires owner auth)."""
        dlg = _AddEmployeeDialog(self)
        dlg.employee_added.connect(self.reload_users)
        dlg.exec()

    def _open_remove_employee(self):
        """Open the Remove Employee dialog (requires owner auth)."""
        dlg = _RemoveEmployeeDialog(self)
        dlg.employee_removed.connect(self.reload_users)
        dlg.exec()

    # ── Public ─────────────────────────────────────────────────

    def reset(self):
        """Called on logout — deselect all cards, hide auth panel."""
        for card in self._user_cards:
            card.setChecked(False)
        self._selected_user = None
        self._auth_panel.setVisible(False)
        self._error_lbl.setVisible(False)
        self._pin_value = ""
        self._pin_dots.set_length(0)
        self._pwd_input.clear()