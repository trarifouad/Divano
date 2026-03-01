"""
login_screen.py  (redesigned)
------------------------------
Full-screen login window — split-panel layout.

Left panel  : brand hero (deep navy gradient, logo, tagline, decorative shapes)
Right panel : user card selector + PIN/password auth

All public signals / methods from the original are preserved:
    login_success(user_dict)    emitted on successful auth
    reset()                     called on logout
    reload_users()              called after employee add/remove
"""

from __future__ import annotations

import qtawesome as qta
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QLineEdit, QPushButton, QScrollArea, QSizePolicy,
    QDialog, QComboBox, QRadioButton, QButtonGroup, QGraphicsDropShadowEffect,
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize, QPropertyAnimation, QEasingCurve, QRect
from PyQt6.QtGui import (
    QFont, QKeyEvent, QLinearGradient, QColor, QPainter,
    QBrush, QPen, QPixmap, QPainterPath,
)

from ui.components.session import Session
from ui.widgets.action_buttons import Btn


# ─────────────────────────────────────────────────────────────
#  DESIGN TOKENS
# ─────────────────────────────────────────────────────────────

_NAVY        = "#1C2C55"
_NAVY_DARK   = "#141E3C"
_NAVY_MID    = "#243464"
_ACCENT      = "#4F7EF7"       # bright blue accent
_ACCENT_SOFT = "#EEF2FF"       # very light blue tint
_SUCCESS     = "#22C55E"
_DANGER      = "#EF4444"
_TEXT_DARK   = "#0F172A"
_TEXT_MUTED  = "#64748B"
_TEXT_LIGHT  = "#94A3B8"
_BORDER      = "#E2E8F0"
_SURFACE     = "#FFFFFF"
_BG          = "#F8FAFC"


# ─────────────────────────────────────────────────────────────
#  STUB DATA  (replace with real API calls)
# ─────────────────────────────────────────────────────────────

_STUB_USERS: list[dict] = [
    {"user_id": 1, "full_name": "Ahmed",  "role": "owner",    "auth_mode": "pin",      "auth_value": "1234"},
    {"user_id": 2, "full_name": "Sara",   "role": "employee", "auth_mode": "password", "auth_value": "sara123"},
    {"user_id": 3, "full_name": "Karim",  "role": "employee", "auth_mode": "pin",      "auth_value": "0000"},
]


def get_users()     -> list[dict]: return list(_STUB_USERS)
def get_owners()    -> list[dict]: return [u for u in _STUB_USERS if u["role"] == "owner"]
def get_employees() -> list[dict]: return [u for u in _STUB_USERS if u["role"] == "employee"]


def add_user(data: dict) -> None:
    next_id = max((u["user_id"] for u in _STUB_USERS), default=0) + 1
    data["user_id"] = next_id
    _STUB_USERS.append(data)


def remove_user(uid: int) -> bool:
    for i, u in enumerate(_STUB_USERS):
        if u["user_id"] == uid:
            _STUB_USERS.pop(i)
            return True
    return False


def _verify(user: dict, entered: str) -> bool:
    return user["auth_value"] == entered


# ─────────────────────────────────────────────────────────────
#  LEFT BRAND PANEL
# ─────────────────────────────────────────────────────────────

class _BrandPanel(QWidget):
    """
    Deep navy gradient hero panel with logo, app name, tagline,
    and subtle decorative circles.  Fixed width = 380 px.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(380)
        self.setObjectName("auth_brand_panel")
        self._build()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(48, 56, 48, 48)
        lay.setSpacing(0)

        # ── Logo circle ──────────────────────────────────────
        logo_wrap = QWidget()
        logo_wrap.setObjectName("auth_logo_circle")
        logo_wrap.setFixedSize(72, 72)
        lw_lay = QVBoxLayout(logo_wrap)
        lw_lay.setContentsMargins(0, 0, 0, 0)

        logo_icon = QLabel()
        logo_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_icon.setPixmap(qta.icon("fa5s.store", color="white").pixmap(32, 32))
        lw_lay.addWidget(logo_icon, alignment=Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(logo_wrap)

        lay.addSpacing(28)

        # ── App name ─────────────────────────────────────────
        app_name = QLabel("Costume Rental")
        app_name.setObjectName("auth_brand_name")
        lay.addWidget(app_name)

        sys_name = QLabel("Management System")
        sys_name.setObjectName("auth_brand_sys")
        lay.addWidget(sys_name)

        lay.addSpacing(20)

        # Divider line
        divider = QFrame()
        divider.setObjectName("auth_brand_divider")
        divider.setFrameShape(QFrame.Shape.HLine)
        divider.setFixedHeight(1)
        lay.addWidget(divider)

        lay.addSpacing(24)

        # ── Tagline ───────────────────────────────────────────
        tagline = QLabel(
            "Streamline your costume inventory,\n"
            "reservations, and payments —\n"
            "all in one place."
        )
        tagline.setObjectName("auth_brand_tagline")
        tagline.setWordWrap(True)
        lay.addWidget(tagline)

        lay.addStretch()

        # ── Feature bullets ───────────────────────────────────
        features = [
            ("fa5s.boxes",         "Smart Inventory Tracking"),
            ("fa5s.calendar-alt",  "Reservation Management"),
            ("fa5s.money-bill-wave","Payment Processing"),
            ("fa5s.chart-line",    "Business Analytics"),
        ]

        for icon_name, text in features:
            row = QWidget()
            rl = QHBoxLayout(row)
            rl.setContentsMargins(0, 0, 0, 0)
            rl.setSpacing(12)

            ic = QLabel()
            ic.setPixmap(qta.icon(icon_name, color="rgba(255,255,255,0.7)").pixmap(14, 14))
            ic.setFixedWidth(18)
            rl.addWidget(ic)

            lbl = QLabel(text)
            lbl.setObjectName("auth_brand_feature")
            rl.addWidget(lbl)
            rl.addStretch()

            lay.addWidget(row)
            lay.addSpacing(8)

        lay.addSpacing(16)

        # ── Version ───────────────────────────────────────────
        ver = QLabel("v1.0.0")
        ver.setObjectName("auth_brand_ver")
        lay.addWidget(ver)

    def paintEvent(self, event):
        """Paint the navy gradient background + decorative circles."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Gradient background
        grad = QLinearGradient(0, 0, 0, self.height())
        grad.setColorAt(0.0, QColor(_NAVY_DARK))
        grad.setColorAt(1.0, QColor(_NAVY_MID))
        painter.fillRect(self.rect(), grad)

        # Decorative circles (top-right overflow)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor(255, 255, 255, 12)))
        painter.drawEllipse(self.width() - 80, -80, 220, 220)

        painter.setBrush(QBrush(QColor(255, 255, 255, 8)))
        painter.drawEllipse(self.width() - 30, 80, 160, 160)

        # Bottom-left decorative circle
        painter.setBrush(QBrush(QColor(79, 126, 247, 30)))
        painter.drawEllipse(-60, self.height() - 140, 200, 200)

        painter.end()
        super().paintEvent(event)


# ─────────────────────────────────────────────────────────────
#  USER CARD  (redesigned)
# ─────────────────────────────────────────────────────────────

class _UserCard(QPushButton):
    """
    Vertical card: circular avatar + name + role pill.
    Selected → accent border + blue-tinted background.
    """

    def __init__(self, user: dict, parent=None):
        super().__init__(parent)
        self._user = user
        self.setCheckable(True)
        self.setObjectName("auth_user_card")
        self.setFixedSize(108, 118)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(10, 14, 10, 12)
        lay.setSpacing(7)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Avatar
        avatar_wrap = QWidget()
        avatar_wrap.setObjectName(
            "auth_avatar_owner" if user["role"] == "owner" else "auth_avatar_emp")
        avatar_wrap.setFixedSize(42, 42)
        aw = QVBoxLayout(avatar_wrap)
        aw.setContentsMargins(0, 0, 0, 0)
        ic = QLabel()
        ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ic_name = "fa5s.user-tie" if user["role"] == "owner" else "fa5s.user"
        ic_color = "#FFFFFF"
        ic.setPixmap(qta.icon(ic_name, color=ic_color).pixmap(18, 18))
        aw.addWidget(ic, alignment=Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(avatar_wrap, alignment=Qt.AlignmentFlag.AlignCenter)

        # Name
        name_lbl = QLabel(user["full_name"])
        name_lbl.setObjectName("auth_card_name")
        name_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name_lbl.setWordWrap(True)
        lay.addWidget(name_lbl)

        # Role pill
        role_text = "Owner" if user["role"] == "owner" else "Staff"
        role_pill = QLabel(role_text)
        role_pill.setObjectName(
            "auth_pill_owner" if user["role"] == "owner" else "auth_pill_emp")
        role_pill.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(role_pill, alignment=Qt.AlignmentFlag.AlignCenter)

    @property
    def user(self) -> dict:
        return self._user


# ─────────────────────────────────────────────────────────────
#  PIN DOT DISPLAY  (redesigned)
# ─────────────────────────────────────────────────────────────

class _PinDots(QWidget):
    """4 animated dot indicators for PIN entry."""

    MAX = 4

    def __init__(self, parent=None):
        super().__init__(parent)
        self._count = 0
        self.setFixedHeight(18)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(16)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._dots: list[QLabel] = []
        for _ in range(self.MAX):
            dot = QLabel()
            dot.setFixedSize(14, 14)
            dot.setObjectName("auth_dot_empty")
            dot.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lay.addWidget(dot)
            self._dots.append(dot)

    def set_length(self, n: int) -> None:
        self._count = max(0, min(n, self.MAX))
        for i, dot in enumerate(self._dots):
            obj = "auth_dot_filled" if i < self._count else "auth_dot_empty"
            dot.setObjectName(obj)
            dot.style().unpolish(dot)
            dot.style().polish(dot)


# ─────────────────────────────────────────────────────────────
#  PASSWORD INPUT  (redesigned)
# ─────────────────────────────────────────────────────────────

class _PasswordInput(QWidget):
    submitted = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(10)

        # Input row with show/hide toggle
        input_frame = QFrame()
        input_frame.setObjectName("auth_input_frame")
        input_frame.setFixedHeight(48)
        input_row = QHBoxLayout(input_frame)
        input_row.setContentsMargins(14, 0, 8, 0)
        input_row.setSpacing(8)

        lock_ic = QLabel()
        lock_ic.setPixmap(qta.icon("fa5s.lock", color=_TEXT_MUTED).pixmap(14, 14))
        input_row.addWidget(lock_ic)

        self._field = QLineEdit()
        self._field.setObjectName("auth_pwd_field_inner")
        self._field.setEchoMode(QLineEdit.EchoMode.Password)
        self._field.setPlaceholderText("Enter password…")
        self._field.returnPressed.connect(self._submit)
        input_row.addWidget(self._field, 1)

        # Eye toggle
        self._eye_btn = QPushButton()
        self._eye_btn.setObjectName("auth_eye_btn")
        self._eye_btn.setFixedSize(32, 32)
        self._eye_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._eye_btn.setIcon(qta.icon("fa5s.eye-slash", color=_TEXT_LIGHT))
        self._eye_btn.setIconSize(QSize(14, 14))
        self._eye_btn.clicked.connect(self._toggle_echo)
        self._showing = False
        input_row.addWidget(self._eye_btn)

        lay.addWidget(input_frame)

        # Wire focus events to toggle #auth_input_frame[focused] property
        # (Qt QSS does not support :focus-within, so we use a dynamic property)
        self._field.focusInEvent  = self._on_field_focus_in
        self._field.focusOutEvent = self._on_field_focus_out
        self._input_frame = input_frame

        # Enter button
        enter_btn = QPushButton("Sign In")
        enter_btn.setObjectName("auth_signin_btn")
        enter_btn.setFixedHeight(48)
        enter_btn.setIcon(qta.icon("fa5s.arrow-right", color="white"))
        enter_btn.setIconSize(QSize(14, 14))
        enter_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        enter_btn.clicked.connect(self._submit)
        lay.addWidget(enter_btn)

    def _on_field_focus_in(self, event):
        self._input_frame.setProperty("focused", True)
        self._input_frame.style().unpolish(self._input_frame)
        self._input_frame.style().polish(self._input_frame)
        QLineEdit.focusInEvent(self._field, event)

    def _on_field_focus_out(self, event):
        self._input_frame.setProperty("focused", False)
        self._input_frame.style().unpolish(self._input_frame)
        self._input_frame.style().polish(self._input_frame)
        QLineEdit.focusOutEvent(self._field, event)

    def _toggle_echo(self):
        self._showing = not self._showing
        if self._showing:
            self._field.setEchoMode(QLineEdit.EchoMode.Normal)
            self._eye_btn.setIcon(qta.icon("fa5s.eye", color=_ACCENT))
        else:
            self._field.setEchoMode(QLineEdit.EchoMode.Password)
            self._eye_btn.setIcon(qta.icon("fa5s.eye-slash", color=_TEXT_LIGHT))

    def _submit(self):
        val = self._field.text()
        if val:
            self.submitted.emit(val)

    def clear(self) -> None:
        self._field.clear()
        if self._showing:
            self._toggle_echo()

    def focus(self) -> None:
        self._field.setFocus()


# ─────────────────────────────────────────────────────────────
#  SHARED DIALOG HELPERS
# ─────────────────────────────────────────────────────────────

def _dlg_input(placeholder: str,
               echo=QLineEdit.EchoMode.Normal,
               height: int = 44) -> QLineEdit:
    f = QLineEdit()
    f.setObjectName("auth_dlg_input")
    f.setPlaceholderText(placeholder)
    f.setEchoMode(echo)
    f.setFixedHeight(height)
    return f


def _dlg_label(text: str) -> QLabel:
    lbl = QLabel(text)
    lbl.setObjectName("auth_dlg_label")
    return lbl


# ─────────────────────────────────────────────────────────────
#  EMPLOYEE MANAGEMENT DIALOG
# ─────────────────────────────────────────────────────────────

class _EmployeeManagementDialog(QDialog):
    action_completed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Manage Employees")
        self.setObjectName("auth_manage_dlg")
        self.setFixedSize(460, 320)
        self.setWindowModality(Qt.WindowModality.ApplicationModal)
        self._parent_window = parent
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(36, 36, 36, 36)
        root.setSpacing(16)

        # Header
        header_row = QHBoxLayout()
        ic = QLabel()
        ic.setPixmap(qta.icon("fa5s.users-cog", color=_NAVY).pixmap(22, 22))
        header_row.addWidget(ic)
        header_row.addSpacing(8)
        title = QLabel("Manage Employees")
        title.setObjectName("auth_dlg_title")
        header_row.addWidget(title)
        header_row.addStretch()
        root.addLayout(header_row)

        desc = QLabel("Select an action to manage employee accounts.")
        desc.setObjectName("auth_dlg_desc")
        desc.setWordWrap(True)
        root.addWidget(desc)

        # Divider
        div = QFrame()
        div.setFrameShape(QFrame.Shape.HLine)
        div.setObjectName("auth_dlg_divider")
        root.addWidget(div)
        root.addSpacing(4)

        add_btn = QPushButton(" Add New Employee")
        add_btn.setObjectName("auth_dlg_add_btn")
        add_btn.setIcon(qta.icon("fa5s.user-plus", color="white"))
        add_btn.setFixedHeight(46)
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.clicked.connect(self._add_employee)
        root.addWidget(add_btn)

        remove_btn = QPushButton(" Remove Employee")
        remove_btn.setObjectName("auth_dlg_remove_btn")
        remove_btn.setIcon(qta.icon("fa5s.user-minus", color=_DANGER))
        remove_btn.setFixedHeight(46)
        remove_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        remove_btn.clicked.connect(self._remove_employee)
        root.addWidget(remove_btn)

        root.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("auth_dlg_cancel_btn")
        cancel_btn.setFixedHeight(38)
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel_btn.clicked.connect(self.close)
        root.addWidget(cancel_btn)

    def _add_employee(self):
        self.close()
        dlg = _AddEmployeeDialog(self._parent_window)
        dlg.employee_added.connect(self.action_completed.emit)
        dlg.exec()

    def _remove_employee(self):
        self.close()
        dlg = _RemoveEmployeeDialog(self._parent_window)
        dlg.employee_removed.connect(self.action_completed.emit)
        dlg.exec()


# ─────────────────────────────────────────────────────────────
#  ADD EMPLOYEE DIALOG
# ─────────────────────────────────────────────────────────────

class _AddEmployeeDialog(QDialog):
    employee_added = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add New Employee")
        self.setObjectName("auth_add_dlg")
        self.setFixedSize(420, 460)
        self.setWindowModality(Qt.WindowModality.ApplicationModal)
        self._owner_user: dict | None = None
        self._owner_pin = ""
        self._step = 1
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(32, 32, 32, 32)
        root.setSpacing(0)

        # ── Step 1: Owner auth ──────────────────────────────────
        self._step1 = QWidget()
        s1 = QVBoxLayout(self._step1)
        s1.setContentsMargins(0, 0, 0, 0)
        s1.setSpacing(14)

        header = QHBoxLayout()
        ic = QLabel()
        ic.setPixmap(qta.icon("fa5s.shield-alt", color=_NAVY).pixmap(20, 20))
        header.addWidget(ic)
        header.addSpacing(8)
        s1_title = QLabel("Owner Verification")
        s1_title.setObjectName("auth_dlg_title")
        header.addWidget(s1_title)
        header.addStretch()
        s1.addLayout(header)

        s1_desc = QLabel(
            "Only owners can add employees.\n"
            "Please verify your identity to continue.")
        s1_desc.setObjectName("auth_dlg_desc")
        s1_desc.setWordWrap(True)
        s1.addWidget(s1_desc)

        div = QFrame()
        div.setFrameShape(QFrame.Shape.HLine)
        div.setObjectName("auth_dlg_divider")
        s1.addWidget(div)

        owners = get_owners()
        if len(owners) > 1:
            s1.addWidget(_dlg_label("Select owner:"))
            self._owner_combo = QComboBox()
            self._owner_combo.setObjectName("auth_dlg_combo")
            self._owner_combo.setFixedHeight(42)
            for o in owners:
                self._owner_combo.addItem(o["full_name"], o)
            s1.addWidget(self._owner_combo)
        else:
            self._owner_combo = None
            if owners:
                self._owner_user = owners[0]
                badge = QLabel(f"👤  {owners[0]['full_name']}  (Owner)")
                badge.setObjectName("auth_dlg_owner_badge")
                badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
                s1.addWidget(badge)

        self._dlg_pin_dots = _PinDots()
        s1.addWidget(self._dlg_pin_dots, alignment=Qt.AlignmentFlag.AlignCenter)

        self._dlg_pin_hint = QLabel("Type your 4-digit PIN on the keyboard")
        self._dlg_pin_hint.setObjectName("auth_pin_hint")
        self._dlg_pin_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        s1.addWidget(self._dlg_pin_hint)

        self._dlg_pwd_field = _dlg_input(
            "Enter owner password…", echo=QLineEdit.EchoMode.Password)
        self._dlg_pwd_field.returnPressed.connect(self._verify_owner)
        s1.addWidget(self._dlg_pwd_field)

        self._dlg_auth_error = QLabel("")
        self._dlg_auth_error.setObjectName("auth_error")
        self._dlg_auth_error.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._dlg_auth_error.setVisible(False)
        s1.addWidget(self._dlg_auth_error)

        s1.addStretch()

        verify_btn = QPushButton("Verify Identity")
        verify_btn.setObjectName("auth_signin_btn")
        verify_btn.setIcon(qta.icon("fa5s.check", color="white"))
        verify_btn.setFixedHeight(46)
        verify_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        verify_btn.clicked.connect(self._verify_owner)
        s1.addWidget(verify_btn)

        root.addWidget(self._step1)

        # ── Step 2: Employee form ───────────────────────────────
        self._step2 = QWidget()
        self._step2.setVisible(False)
        s2 = QVBoxLayout(self._step2)
        s2.setContentsMargins(0, 0, 0, 0)
        s2.setSpacing(14)

        header2 = QHBoxLayout()
        ic2 = QLabel()
        ic2.setPixmap(qta.icon("fa5s.user-plus", color=_NAVY).pixmap(20, 20))
        header2.addWidget(ic2)
        header2.addSpacing(8)
        s2_title = QLabel("New Employee")
        s2_title.setObjectName("auth_dlg_title")
        header2.addWidget(s2_title)
        header2.addStretch()
        s2.addLayout(header2)

        div2 = QFrame()
        div2.setFrameShape(QFrame.Shape.HLine)
        div2.setObjectName("auth_dlg_divider")
        s2.addWidget(div2)

        s2.addWidget(_dlg_label("Full Name"))
        self._name_input = _dlg_input("e.g. Karim Boudiaf")
        s2.addWidget(self._name_input)

        s2.addWidget(_dlg_label("Authentication Method"))
        mode_row = QHBoxLayout()
        mode_row.setSpacing(16)
        self._mode_group = QButtonGroup(self)
        self._pin_radio = QRadioButton("4-digit PIN")
        self._pin_radio.setObjectName("auth_radio")
        self._pin_radio.setChecked(True)
        self._pwd_radio = QRadioButton("Password")
        self._pwd_radio.setObjectName("auth_radio")
        self._mode_group.addButton(self._pin_radio, 0)
        self._mode_group.addButton(self._pwd_radio, 1)
        mode_row.addWidget(self._pin_radio)
        mode_row.addWidget(self._pwd_radio)
        mode_row.addStretch()
        s2.addLayout(mode_row)

        s2.addWidget(_dlg_label("PIN / Password"))
        self._value_input = _dlg_input(
            "4-digit PIN or password…", echo=QLineEdit.EchoMode.Password)
        s2.addWidget(self._value_input)

        self._form_error = QLabel("")
        self._form_error.setObjectName("auth_error")
        self._form_error.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._form_error.setVisible(False)
        s2.addWidget(self._form_error)

        s2.addStretch()

        save_btn = QPushButton("Add Employee")
        save_btn.setObjectName("auth_signin_btn")
        save_btn.setIcon(qta.icon("fa5s.user-plus", color="white"))
        save_btn.setFixedHeight(46)
        save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        save_btn.clicked.connect(self._save_employee)
        s2.addWidget(save_btn)

        root.addWidget(self._step2)

        self._refresh_owner_auth_widgets()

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
        entered = self._owner_pin if owner["auth_mode"] == "pin" else self._dlg_pwd_field.text()
        if not entered:
            self._dlg_auth_error.setText("Please enter your PIN or password.")
            self._dlg_auth_error.setVisible(True)
            return
        if _verify(owner, entered):
            self._step = 2
            self._step1.setVisible(False)
            self._step2.setVisible(True)
            self._name_input.setFocus()
        else:
            self._owner_pin = ""
            self._dlg_pin_dots.set_length(0)
            self._dlg_pwd_field.clear()
            self._dlg_auth_error.setText("Incorrect credentials. Please try again.")
            self._dlg_auth_error.setVisible(True)

    def _save_employee(self):
        name = self._name_input.text().strip()
        if not name:
            self._form_error.setText("Full name is required.")
            self._form_error.setVisible(True)
            return
        is_pin = self._pin_radio.isChecked()
        value = self._value_input.text().strip()
        if is_pin and (not value.isdigit() or len(value) != 4):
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
#  REMOVE EMPLOYEE DIALOG
# ─────────────────────────────────────────────────────────────

class _RemoveEmployeeDialog(QDialog):
    employee_removed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Remove Employee")
        self.setObjectName("auth_add_dlg")
        self.setFixedSize(420, 440)
        self.setWindowModality(Qt.WindowModality.ApplicationModal)
        self._owner_user: dict | None = None
        self._owner_pin = ""
        self._step = 1
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(32, 32, 32, 32)
        root.setSpacing(0)

        # ── Step 1 ──────────────────────────────────────────────
        self._step1 = QWidget()
        s1 = QVBoxLayout(self._step1)
        s1.setContentsMargins(0, 0, 0, 0)
        s1.setSpacing(14)

        header = QHBoxLayout()
        ic = QLabel()
        ic.setPixmap(qta.icon("fa5s.shield-alt", color=_NAVY).pixmap(20, 20))
        header.addWidget(ic)
        header.addSpacing(8)
        s1_title = QLabel("Owner Verification")
        s1_title.setObjectName("auth_dlg_title")
        header.addWidget(s1_title)
        header.addStretch()
        s1.addLayout(header)

        s1_desc = QLabel(
            "Only owners can remove employees.\n"
            "Please verify your identity to continue.")
        s1_desc.setObjectName("auth_dlg_desc")
        s1_desc.setWordWrap(True)
        s1.addWidget(s1_desc)

        div = QFrame()
        div.setFrameShape(QFrame.Shape.HLine)
        div.setObjectName("auth_dlg_divider")
        s1.addWidget(div)

        owners = get_owners()
        if len(owners) > 1:
            s1.addWidget(_dlg_label("Select owner:"))
            self._owner_combo = QComboBox()
            self._owner_combo.setObjectName("auth_dlg_combo")
            self._owner_combo.setFixedHeight(42)
            for o in owners:
                self._owner_combo.addItem(o["full_name"], o)
            s1.addWidget(self._owner_combo)
        else:
            self._owner_combo = None
            if owners:
                self._owner_user = owners[0]
                badge = QLabel(f"👤  {owners[0]['full_name']}  (Owner)")
                badge.setObjectName("auth_dlg_owner_badge")
                badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
                s1.addWidget(badge)

        self._dlg_pin_dots = _PinDots()
        s1.addWidget(self._dlg_pin_dots, alignment=Qt.AlignmentFlag.AlignCenter)

        self._dlg_pin_hint = QLabel("Type your 4-digit PIN on the keyboard")
        self._dlg_pin_hint.setObjectName("auth_pin_hint")
        self._dlg_pin_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        s1.addWidget(self._dlg_pin_hint)

        self._dlg_pwd_field = _dlg_input(
            "Enter owner password…", echo=QLineEdit.EchoMode.Password)
        self._dlg_pwd_field.returnPressed.connect(self._verify_owner)
        s1.addWidget(self._dlg_pwd_field)

        self._dlg_auth_error = QLabel("")
        self._dlg_auth_error.setObjectName("auth_error")
        self._dlg_auth_error.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._dlg_auth_error.setVisible(False)
        s1.addWidget(self._dlg_auth_error)

        s1.addStretch()

        verify_btn = QPushButton("Verify Identity")
        verify_btn.setObjectName("auth_signin_btn")
        verify_btn.setIcon(qta.icon("fa5s.check", color="white"))
        verify_btn.setFixedHeight(46)
        verify_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        verify_btn.clicked.connect(self._verify_owner)
        s1.addWidget(verify_btn)

        root.addWidget(self._step1)

        # ── Step 2 ──────────────────────────────────────────────
        self._step2 = QWidget()
        self._step2.setVisible(False)
        s2 = QVBoxLayout(self._step2)
        s2.setContentsMargins(0, 0, 0, 0)
        s2.setSpacing(14)

        header2 = QHBoxLayout()
        ic2 = QLabel()
        ic2.setPixmap(qta.icon("fa5s.user-minus", color=_DANGER).pixmap(20, 20))
        header2.addWidget(ic2)
        header2.addSpacing(8)
        s2_title = QLabel("Remove Employee")
        s2_title.setObjectName("auth_dlg_title")
        header2.addWidget(s2_title)
        header2.addStretch()
        s2.addLayout(header2)

        div2 = QFrame()
        div2.setFrameShape(QFrame.Shape.HLine)
        div2.setObjectName("auth_dlg_divider")
        s2.addWidget(div2)

        s2.addWidget(_dlg_label("Select employee to remove:"))
        self._emp_combo = QComboBox()
        self._emp_combo.setObjectName("auth_dlg_combo")
        self._emp_combo.setFixedHeight(42)
        s2.addWidget(self._emp_combo)

        # Warning banner
        self._warn_banner = QFrame()
        self._warn_banner.setObjectName("auth_warn_banner")
        self._warn_banner.setVisible(False)
        wb_lay = QHBoxLayout(self._warn_banner)
        wb_lay.setContentsMargins(12, 8, 12, 8)
        wb_lay.setSpacing(8)
        warn_ic = QLabel()
        warn_ic.setPixmap(qta.icon("fa5s.exclamation-triangle", color="#B45309").pixmap(14, 14))
        wb_lay.addWidget(warn_ic)
        self._warn_lbl = QLabel("")
        self._warn_lbl.setObjectName("auth_warn_text")
        self._warn_lbl.setWordWrap(True)
        wb_lay.addWidget(self._warn_lbl, 1)
        s2.addWidget(self._warn_banner)

        self._form_error = QLabel("")
        self._form_error.setObjectName("auth_error")
        self._form_error.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._form_error.setVisible(False)
        s2.addWidget(self._form_error)

        s2.addStretch()

        remove_btn = QPushButton("Remove Employee")
        remove_btn.setObjectName("auth_danger_btn")
        remove_btn.setIcon(qta.icon("fa5s.trash-alt", color="white"))
        remove_btn.setFixedHeight(46)
        remove_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        remove_btn.clicked.connect(self._do_remove)
        s2.addWidget(remove_btn)

        root.addWidget(self._step2)
        self._refresh_owner_auth_widgets()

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
        entered = self._owner_pin if owner["auth_mode"] == "pin" else self._dlg_pwd_field.text()
        if not entered:
            self._dlg_auth_error.setText("Please enter your PIN or password.")
            self._dlg_auth_error.setVisible(True)
            return
        if _verify(owner, entered):
            self._step = 2
            self._step1.setVisible(False)
            self._step2.setVisible(True)
            self._populate_employees()
        else:
            self._owner_pin = ""
            self._dlg_pin_dots.set_length(0)
            self._dlg_pwd_field.clear()
            self._dlg_auth_error.setText("Incorrect credentials. Please try again.")
            self._dlg_auth_error.setVisible(True)

    def _populate_employees(self):
        self._emp_combo.clear()
        employees = get_employees()
        if not employees:
            self._form_error.setText("No employees to remove.")
            self._form_error.setVisible(True)
            return
        for emp in employees:
            self._emp_combo.addItem(emp["full_name"], emp)
        self._emp_combo.currentIndexChanged.connect(self._on_emp_selected)
        self._on_emp_selected()

    def _on_emp_selected(self, _index=0):
        emp = self._emp_combo.currentData()
        if emp:
            self._warn_lbl.setText(
                f"This will permanently remove \"{emp['full_name']}\" from the system.")
            self._warn_banner.setVisible(True)

    def _do_remove(self):
        emp = self._emp_combo.currentData()
        if emp is None:
            self._form_error.setText("No employee selected.")
            self._form_error.setVisible(True)
            return
        remove_user(emp["user_id"])
        self.employee_removed.emit()
        self.accept()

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
#  LOGIN SCREEN  (redesigned — split panel)
# ─────────────────────────────────────────────────────────────

class LoginScreen(QWidget):
    """
    Full-screen split-panel login widget.

    Left  → brand hero (_BrandPanel, navy gradient)
    Right → user card selector + PIN / password auth

    Public API (unchanged from original):
        login_success  pyqtSignal(dict)
        reset()
        reload_users()
    """
    login_success = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("auth_screen")
        self._selected_user: dict | None = None
        self._user_cards:    list[_UserCard] = []
        self._pin_value = ""
        self._add_card: QPushButton | None = None
        self._build_ui()
        self._load_users()
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    # ── Build ──────────────────────────────────────────────────

    def _build_ui(self):
        outer = QHBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # LEFT: brand panel
        self._brand = _BrandPanel()
        outer.addWidget(self._brand)

        # RIGHT: login panel
        right = QWidget()
        right.setObjectName("auth_right_panel")
        right.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        right_lay = QVBoxLayout(right)
        right_lay.setContentsMargins(0, 0, 0, 0)
        right_lay.setSpacing(0)

        # ── Scrollable center content ─────────────────────────
        scroll = QScrollArea()
        scroll.setObjectName("auth_right_scroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        content = QWidget()
        content.setObjectName("auth_content")
        content_lay = QVBoxLayout(content)
        content_lay.setContentsMargins(64, 56, 64, 56)
        content_lay.setSpacing(0)
        content_lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # ── Welcome header ────────────────────────────────────
        welcome = QLabel("Welcome back 👋")
        welcome.setObjectName("auth_right_welcome")
        content_lay.addWidget(welcome)

        content_lay.addSpacing(4)

        subtitle = QLabel("Select your profile to continue")
        subtitle.setObjectName("auth_right_subtitle")
        content_lay.addWidget(subtitle)

        content_lay.addSpacing(32)

        # ── Divider with label ────────────────────────────────
        sec_row = QHBoxLayout()
        sec_line_l = QFrame()
        sec_line_l.setFrameShape(QFrame.Shape.HLine)
        sec_line_l.setObjectName("auth_sec_divider")
        sec_label = QLabel("CHOOSE ACCOUNT")
        sec_label.setObjectName("auth_sec_label")
        sec_line_r = QFrame()
        sec_line_r.setFrameShape(QFrame.Shape.HLine)
        sec_line_r.setObjectName("auth_sec_divider")
        sec_row.addWidget(sec_line_l, 1)
        sec_row.addSpacing(12)
        sec_row.addWidget(sec_label)
        sec_row.addSpacing(12)
        sec_row.addWidget(sec_line_r, 1)
        content_lay.addLayout(sec_row)

        content_lay.addSpacing(20)

        # ── User cards ────────────────────────────────────────
        self._cards_scroll = QScrollArea()
        self._cards_scroll.setObjectName("auth_cards_scroll")
        self._cards_scroll.setWidgetResizable(True)
        self._cards_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._cards_scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._cards_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._cards_scroll.setFixedHeight(132)

        self._cards_w = QWidget()
        self._cards_w.setObjectName("auth_cards_container")
        self._cards_lay = QHBoxLayout(self._cards_w)
        self._cards_lay.setContentsMargins(2, 4, 2, 4)
        self._cards_lay.setSpacing(12)
        self._cards_lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._cards_scroll.setWidget(self._cards_w)
        content_lay.addWidget(self._cards_scroll)

        content_lay.addSpacing(28)

        # ── Auth panel ────────────────────────────────────────
        self._auth_panel = QFrame()
        self._auth_panel.setObjectName("auth_panel")
        self._auth_panel.setVisible(False)
        self._auth_panel.setMaximumWidth(460)
        auth_lay = QVBoxLayout(self._auth_panel)
        auth_lay.setContentsMargins(0, 0, 0, 0)
        auth_lay.setSpacing(12)

        # Selected user greeting
        self._greeting_lbl = QLabel("")
        self._greeting_lbl.setObjectName("auth_greeting")
        self._greeting_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        auth_lay.addWidget(self._greeting_lbl)

        # Auth mode label
        self._auth_mode_lbl = QLabel("")
        self._auth_mode_lbl.setObjectName("auth_mode_label")
        self._auth_mode_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        auth_lay.addWidget(self._auth_mode_lbl)

        auth_lay.addSpacing(8)

        # PIN dots
        self._pin_dots = _PinDots()
        auth_lay.addWidget(self._pin_dots, alignment=Qt.AlignmentFlag.AlignCenter)

        self._pin_hint = QLabel("Type your 4-digit PIN on the keyboard")
        self._pin_hint.setObjectName("auth_pin_hint")
        self._pin_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        auth_lay.addWidget(self._pin_hint)

        # Password input
        self._pwd_input = _PasswordInput()
        self._pwd_input.submitted.connect(self._try_login)
        self._pwd_input.setVisible(False)
        auth_lay.addWidget(self._pwd_input)

        # Error label
        self._error_lbl = QLabel("")
        self._error_lbl.setObjectName("auth_error")
        self._error_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._error_lbl.setVisible(False)
        auth_lay.addWidget(self._error_lbl)

        # Switch user link
        switch_btn = QPushButton("← Switch account")
        switch_btn.setObjectName("auth_switch_btn")
        switch_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        switch_btn.clicked.connect(self._deselect_user)
        auth_lay.addWidget(switch_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        content_lay.addWidget(self._auth_panel, alignment=Qt.AlignmentFlag.AlignHCenter)
        content_lay.addStretch()

        # ── Manage employees button ───────────────────────────
        manage_row = QHBoxLayout()
        manage_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        manage_btn = QPushButton()
        manage_btn.setObjectName("auth_manage_link")
        manage_btn.setText("  Manage Employees")
        manage_btn.setIcon(qta.icon("fa5s.users-cog", color="#475569"))
        manage_btn.setIconSize(QSize(14, 14))
        manage_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        manage_btn.clicked.connect(self._open_employee_management)
        manage_row.addWidget(manage_btn)
        content_lay.addLayout(manage_row)

        scroll.setWidget(content)
        right_lay.addWidget(scroll)
        outer.addWidget(right)

    # ── Load user cards ────────────────────────────────────────

    def _load_users(self):
        for user in get_users():
            card = _UserCard(user)
            card.clicked.connect(lambda _, c=card: self._select_user(c))
            self._cards_lay.addWidget(card)
            self._user_cards.append(card)

        # Add employee card
        self._add_card = QPushButton()
        self._add_card.setObjectName("auth_add_card")
        self._add_card.setFixedSize(108, 118)
        self._add_card.setCursor(Qt.CursorShape.PointingHandCursor)

        add_lay = QVBoxLayout(self._add_card)
        add_lay.setContentsMargins(10, 14, 10, 12)
        add_lay.setSpacing(7)
        add_lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        plus_wrap = QWidget()
        plus_wrap.setObjectName("auth_add_icon_wrap")
        plus_wrap.setFixedSize(42, 42)
        pw = QVBoxLayout(plus_wrap)
        pw.setContentsMargins(0, 0, 0, 0)
        plus_ic = QLabel()
        plus_ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
        plus_ic.setPixmap(qta.icon("fa5s.plus", color=_TEXT_MUTED).pixmap(16, 16))
        pw.addWidget(plus_ic, alignment=Qt.AlignmentFlag.AlignCenter)
        add_lay.addWidget(plus_wrap, alignment=Qt.AlignmentFlag.AlignCenter)

        add_lbl = QLabel("Add\nEmployee")
        add_lbl.setObjectName("auth_add_label")
        add_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        add_lbl.setWordWrap(True)
        add_lay.addWidget(add_lbl)

        self._add_card.clicked.connect(self._open_add_employee)
        self._cards_lay.addWidget(self._add_card)

    def reload_users(self):
        for card in self._user_cards:
            self._cards_lay.removeWidget(card)
            card.deleteLater()
        self._user_cards.clear()
        if self._add_card is not None:
            self._cards_lay.removeWidget(self._add_card)
            self._add_card.deleteLater()
            self._add_card = None
        self._load_users()

    # ── Interaction ────────────────────────────────────────────

    def _select_user(self, selected: _UserCard):
        for card in self._user_cards:
            card.setChecked(card is selected)

        self._selected_user = selected.user
        self._error_lbl.setVisible(False)
        self._pin_value = ""
        self._pin_dots.set_length(0)
        self._pwd_input.clear()

        name = self._selected_user["full_name"]
        role = "Owner" if self._selected_user["role"] == "owner" else "Employee"
        self._greeting_lbl.setText(f"Hello, {name}")
        is_pin = self._selected_user["auth_mode"] == "pin"
        self._auth_mode_lbl.setText(
            "🔢  Enter your 4-digit PIN" if is_pin else "🔒  Enter your password")
        self._pin_dots.setVisible(is_pin)
        self._pin_hint.setVisible(is_pin)
        self._pwd_input.setVisible(not is_pin)
        self._auth_panel.setVisible(True)

        if not is_pin:
            self._pwd_input.focus()
        else:
            self.setFocus()

    def _deselect_user(self):
        """Clear selection and return to user card picker."""
        for card in self._user_cards:
            card.setChecked(False)
        self._selected_user = None
        self._auth_panel.setVisible(False)
        self._error_lbl.setVisible(False)
        self._pin_value = ""
        self._pin_dots.set_length(0)
        self._pwd_input.clear()

    def _try_login(self, value: str):
        if self._selected_user is None:
            return
        if _verify(self._selected_user, value):
            Session.login(self._selected_user)
            self.login_success.emit(self._selected_user)
        else:
            self._pin_value = ""
            self._pin_dots.set_length(0)
            self._pwd_input.clear()
            self._error_lbl.setText("Incorrect PIN or password. Please try again.")
            self._error_lbl.setVisible(True)

    # ── Keyboard PIN ───────────────────────────────────────────

    def keyPressEvent(self, event: QKeyEvent):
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
        dlg = _EmployeeManagementDialog(self)
        dlg.action_completed.connect(self.reload_users)
        dlg.exec()

    def _open_add_employee(self):
        dlg = _AddEmployeeDialog(self)
        dlg.employee_added.connect(self.reload_users)
        dlg.exec()

    # ── Public ─────────────────────────────────────────────────

    def reset(self):
        for card in self._user_cards:
            card.setChecked(False)
        self._selected_user = None
        self._auth_panel.setVisible(False)
        self._error_lbl.setVisible(False)
        self._pin_value = ""
        self._pin_dots.set_length(0)
        self._pwd_input.clear()