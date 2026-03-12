"""
login_screen.py  (redesigned)
------------------------------
Full-screen login window — split-panel layout.

Left panel  : brand hero (deep navy gradient, logo, tagline, decorative shapes)
Right panel : user card selector + password auth

All public signals / methods from the original are preserved:
    login_success(user_dict)    emitted on successful auth
    reset()                     called on logout
    reload_users()              called after employee add/remove
"""

from __future__ import annotations

import qtawesome as qta
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QDialog,
    QComboBox,
    QGraphicsBlurEffect,
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import (
    QLinearGradient,
    QColor,
    QPainter,
    QBrush,
)

from ui.components.session import Session
from ui.widgets.action_buttons import Btn


# ─────────────────────────────────────────────────────────────
#  DESIGN TOKENS
# ─────────────────────────────────────────────────────────────

_NAVY = "#1C2C55"
_NAVY_DARK = "#141E3C"
_NAVY_MID = "#243464"
_ACCENT = "#4F7EF7"
_DANGER = "#EF4444"
_TEXT_MUTED = "#64748B"
_TEXT_LIGHT = "#94A3B8"


import httpx
from config.enums import UserRole

# ─────────────────────────────────────────────────────────────
#  API CLIENT SETTINGS
# ─────────────────────────────────────────────────────────────
_API_URL = "http://127.0.0.1:8000/api/v1"


def get_users() -> list[dict]:
    """Fetch all active users from the backend API."""
    try:
        with httpx.Client(timeout=5.0) as client:
            resp = client.get(f"{_API_URL}/users/")
            if resp.status_code == 200:
                return resp.json()
    except Exception as e:
        print(f"Error fetching users: {e}")
    return []


def get_owners() -> list[dict]:
    return [u for u in get_users() if u["role"] == "owner"]


def get_employees() -> list[dict]:
    return [u for u in get_users() if u["role"] == "employee"]


def add_user(data: dict) -> bool:
    """Create a new user via the backend API."""
    try:
        # Map fields if necessary
        payload = {
            "username": data.get("username")
            or data.get("full_name").split()[0].lower(),
            "full_name": data["full_name"],
            "role": data["role"],
            "password": data.get("password") or data.get("auth_value"),
            "is_active": True,
        }
        with httpx.Client(timeout=5.0) as client:
            resp = client.post(f"{_API_URL}/users/", json=payload)
            return resp.status_code == 200
    except Exception as e:
        print(f"Error adding user: {e}")
        return False


def remove_user(uid: int) -> bool:
    """Deactivate a user via the backend API."""
    try:
        with httpx.Client(timeout=5.0) as client:
            resp = client.delete(f"{_API_URL}/users/{uid}")
            return resp.status_code == 200
    except Exception as e:
        print(f"Error removing user: {e}")
        return False


def _verify_login(username: str, password: str) -> dict | None:
    """Verify credentials via the backend API."""
    try:
        payload = {"username": username, "password": password}
        with httpx.Client(timeout=5.0) as client:
            resp = client.post(f"{_API_URL}/users/login", json=payload)
            if resp.status_code == 200:
                return resp.json()
    except Exception as e:
        print(f"Error during login: {e}")
    return None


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
            ("fa5s.boxes", "Smart Inventory Tracking"),
            ("fa5s.calendar-alt", "Reservation Management"),
            ("fa5s.money-bill-wave", "Payment Processing"),
            ("fa5s.chart-line", "Business Analytics"),
        ]

        for icon_name, text in features:
            row = QWidget()
            rl = QHBoxLayout(row)
            rl.setContentsMargins(0, 0, 0, 0)
            rl.setSpacing(12)

            ic = QLabel()
            ic.setPixmap(
                qta.icon(icon_name, color="rgba(255,255,255,0.7)").pixmap(14, 14)
            )
            ic.setFixedWidth(18)
            rl.addWidget(ic)

            lbl = QLabel(text)
            lbl.setObjectName("auth_brand_feature")
            rl.addWidget(lbl)
            rl.addStretch()

            lay.addWidget(row)
            lay.addSpacing(8)

        lay.addSpacing(16)

        # ── Built By section ──────────────────────────────────
        dev_box = QFrame()
        dev_box.setObjectName("auth_dev_box")
        dev_lay = QVBoxLayout(dev_box)
        dev_lay.setContentsMargins(0, 12, 0, 4)
        dev_lay.setSpacing(6)

        dev_header = QHBoxLayout()
        dev_header.setSpacing(7)
        dev_ic = QLabel()
        dev_ic.setPixmap(
            qta.icon("fa5s.laptop-code", color="rgba(255,255,255,0.45)").pixmap(12, 12)
        )
        dev_header_lbl = QLabel("BUILT BY")
        dev_header_lbl.setObjectName("auth_dev_title")
        dev_header.addWidget(dev_ic)
        dev_header.addWidget(dev_header_lbl)
        dev_header.addStretch()
        dev_lay.addLayout(dev_header)
        dev_lay.addSpacing(18)

        _DEVS = [
            {
                "name": "Trari Nour El Fouad",
                "role": "Frontend",
                "github": "https://github.com/trarifouad",
                "handle": "trarifouad",
            },
            {
                "name": "Boutera Ahmed Yassine",
                "role": "Backend",
                "github": "https://github.com/ay-boutera",
                "handle": "ay-boutera",
            },
        ]

        for dev in _DEVS:
            row = QHBoxLayout()
            row.setSpacing(0)

            left = QVBoxLayout()
            left.setSpacing(1)
            name_lbl = QLabel(dev["name"])
            name_lbl.setObjectName("auth_dev_name")
            role_lbl = QLabel(dev["role"])
            role_lbl.setObjectName("auth_dev_role")
            left.addWidget(name_lbl)
            left.addWidget(role_lbl)

            gh_ic = QLabel()
            gh_ic.setPixmap(
                qta.icon("fa5b.github", color="rgba(255,255,255,0.40)").pixmap(12, 12)
            )

            gh_lbl = QLabel(
                f'<a href="{dev["github"]}" '
                f'style="color:rgba(130,168,255,0.85);text-decoration:none;">'
                f'{dev["handle"]}'
                f"</a>"
            )
            gh_lbl.setObjectName("auth_dev_github")
            gh_lbl.setOpenExternalLinks(True)
            gh_lbl.setTextInteractionFlags(
                Qt.TextInteractionFlag.TextBrowserInteraction
            )

            gh_row = QHBoxLayout()
            gh_row.setSpacing(4)
            gh_row.setContentsMargins(0, 0, 0, 0)
            gh_row.addWidget(gh_ic)
            gh_row.addWidget(gh_lbl)

            row.addLayout(left)
            row.addStretch()
            row.addLayout(gh_row)
            dev_lay.addLayout(row)

        lay.addWidget(dev_box)

        lay.addSpacing(12)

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
        self.setFixedSize(168, 196)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 22, 14, 20)
        lay.setSpacing(12)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Avatar
        avatar_wrap = QWidget()
        avatar_wrap.setObjectName(
            "auth_avatar_owner" if user["role"] == "owner" else "auth_avatar_emp"
        )
        avatar_wrap.setFixedSize(72, 72)
        aw = QVBoxLayout(avatar_wrap)
        aw.setContentsMargins(0, 0, 0, 0)
        ic = QLabel()
        ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ic_name = "fa5s.user-tie" if user["role"] == "owner" else "fa5s.user"
        ic_color = "#FFFFFF"
        ic.setPixmap(qta.icon(ic_name, color=ic_color).pixmap(30, 30))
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
            "auth_pill_owner" if user["role"] == "owner" else "auth_pill_emp"
        )
        role_pill.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(role_pill, alignment=Qt.AlignmentFlag.AlignCenter)

    @property
    def user(self) -> dict:
        return self._user


# ─────────────────────────────────────────────────────────────
#  PASSWORD INPUT  (redesigned)
# ─────────────────────────────────────────────────────────────


class _PasswordInput(QWidget):
    submitted = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(380)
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
        self._field.focusInEvent = self._on_field_focus_in
        self._field.focusOutEvent = self._on_field_focus_out
        self._input_frame = input_frame

        # Enter button
        enter_btn = Btn("Sign In", "fa5s.arrow-right", "primary", size=48)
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


def _dlg_input(
    placeholder: str, echo=QLineEdit.EchoMode.Normal, height: int = 44
) -> QLineEdit:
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

        add_btn = Btn("Add New Employee", "fa5s.user-plus", "primary", size=46)
        add_btn.clicked.connect(self._add_employee)
        root.addWidget(add_btn)

        remove_btn = Btn(
            "Remove Employee", "fa5s.user-minus", "danger", outline=True, size=46
        )
        remove_btn.clicked.connect(self._remove_employee)
        root.addWidget(remove_btn)

        root.addStretch()

        cancel_btn = Btn("Cancel", "fa5s.times", "secondary", size=38)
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
#  SHARED: Owner Verification Step  (used by Add / Remove)
# ─────────────────────────────────────────────────────────────


def _build_owner_verify_step(dialog, description: str) -> QWidget:
    """
    Build the common owner-verification widget (Step 1) and wire it
    to ``dialog._verify_owner``.  Sets the following attributes on *dialog*:

    * ``_owner_combo``     – QComboBox or None
    * ``_owner_user``      – dict or None
    * ``_dlg_pwd_field``   – QLineEdit
    * ``_dlg_auth_error``  – QLabel
    """
    step = QWidget()
    lay = QVBoxLayout(step)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(14)

    # Header
    hdr = QHBoxLayout()
    ic = QLabel()
    ic.setPixmap(qta.icon("fa5s.shield-alt", color=_NAVY).pixmap(20, 20))
    hdr.addWidget(ic)
    hdr.addSpacing(8)
    title = QLabel("Owner Verification")
    title.setObjectName("auth_dlg_title")
    hdr.addWidget(title)
    hdr.addStretch()
    lay.addLayout(hdr)

    desc = QLabel(description)
    desc.setObjectName("auth_dlg_desc")
    desc.setWordWrap(True)
    lay.addWidget(desc)

    div = QFrame()
    div.setFrameShape(QFrame.Shape.HLine)
    div.setObjectName("auth_dlg_divider")
    lay.addWidget(div)

    # Owner selector
    owners = get_owners()
    if len(owners) > 1:
        lay.addWidget(_dlg_label("Select owner:"))
        dialog._owner_combo = QComboBox()
        dialog._owner_combo.setObjectName("auth_dlg_combo")
        dialog._owner_combo.setFixedHeight(42)
        for o in owners:
            dialog._owner_combo.addItem(o["full_name"], o)
        lay.addWidget(dialog._owner_combo)
    else:
        dialog._owner_combo = None
        if owners:
            dialog._owner_user = owners[0]
            badge = QLabel(f"👤  {owners[0]['full_name']}  (Owner)")
            badge.setObjectName("auth_dlg_owner_badge")
            badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lay.addWidget(badge)

    dialog._dlg_pwd_field = _dlg_input(
        "Enter owner password…", echo=QLineEdit.EchoMode.Password
    )
    dialog._dlg_pwd_field.returnPressed.connect(dialog._verify_owner)
    lay.addWidget(dialog._dlg_pwd_field)

    dialog._dlg_auth_error = QLabel("")
    dialog._dlg_auth_error.setObjectName("auth_error")
    dialog._dlg_auth_error.setAlignment(Qt.AlignmentFlag.AlignCenter)
    dialog._dlg_auth_error.setVisible(False)
    lay.addWidget(dialog._dlg_auth_error)

    lay.addStretch()

    verify_btn = Btn("Verify Identity", "fa5s.check", "primary", size=46)
    verify_btn.clicked.connect(dialog._verify_owner)
    lay.addWidget(verify_btn)

    return step


class _OwnerVerifyMixin:
    """Shared owner-verification logic for employee dialogs."""

    def _current_owner(self) -> dict | None:
        if self._owner_combo is not None:
            return self._owner_combo.currentData()
        return self._owner_user

    def _verify_owner(self):
        owner = self._current_owner()
        if owner is None:
            return
        entered = self._dlg_pwd_field.text()
        if not entered:
            self._dlg_auth_error.setText("Please enter your password.")
            self._dlg_auth_error.setVisible(True)
            return

        # Verify via API
        username = owner.get("username") or owner.get("full_name").split()[0].lower()
        verified_user = _verify_login(username, entered)

        if verified_user:
            self._step1.setVisible(False)
            self._step2.setVisible(True)
            self._on_owner_verified()
        else:
            self._dlg_pwd_field.clear()
            self._dlg_auth_error.setText("Incorrect password. Please try again.")
            self._dlg_auth_error.setVisible(True)

    def _on_owner_verified(self):
        """Override in subclass to run after successful owner auth."""
        raise NotImplementedError


# ─────────────────────────────────────────────────────────────
#  ADD EMPLOYEE DIALOG
# ─────────────────────────────────────────────────────────────


class _AddEmployeeDialog(_OwnerVerifyMixin, QDialog):
    employee_added = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add New Employee")
        self.setObjectName("auth_add_dlg")
        self.setFixedSize(420, 460)
        self.setWindowModality(Qt.WindowModality.ApplicationModal)
        self._owner_user: dict | None = None
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(32, 32, 32, 32)
        root.setSpacing(0)

        # Step 1 — owner auth (shared)
        self._step1 = _build_owner_verify_step(
            self,
            "Only owners can add employees.\nPlease verify your identity to continue.",
        )
        root.addWidget(self._step1)

        # Step 2 — employee form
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

        s2.addWidget(_dlg_label("Password"))
        self._value_input = _dlg_input(
            "Enter password…", echo=QLineEdit.EchoMode.Password
        )
        s2.addWidget(self._value_input)

        self._form_error = QLabel("")
        self._form_error.setObjectName("auth_error")
        self._form_error.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._form_error.setVisible(False)
        s2.addWidget(self._form_error)

        s2.addStretch()

        save_btn = Btn("Add Employee", "fa5s.user-plus", "primary", size=46)
        save_btn.clicked.connect(self._save_employee)
        s2.addWidget(save_btn)

        root.addWidget(self._step2)
        self._dlg_pwd_field.setFocus()

    def _on_owner_verified(self):
        self._name_input.setFocus()

    def _save_employee(self):
        name = self._name_input.text().strip()
        if not name:
            self._form_error.setText("Full name is required.")
            self._form_error.setVisible(True)
            return
        value = self._value_input.text().strip()
        if not value:
            self._form_error.setText("Password is required.")
            self._form_error.setVisible(True)
            return
        add_user(
            {
                "full_name": name,
                "role": "employee",
                "auth_mode": "password",
                "auth_value": value,
            }
        )
        self.employee_added.emit()
        self.accept()


# ─────────────────────────────────────────────────────────────
#  REMOVE EMPLOYEE DIALOG
# ─────────────────────────────────────────────────────────────


class _RemoveEmployeeDialog(_OwnerVerifyMixin, QDialog):
    employee_removed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Remove Employee")
        self.setObjectName("auth_add_dlg")
        self.setFixedSize(420, 440)
        self.setWindowModality(Qt.WindowModality.ApplicationModal)
        self._owner_user: dict | None = None
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(32, 32, 32, 32)
        root.setSpacing(0)

        # Step 1 — owner auth (shared)
        self._step1 = _build_owner_verify_step(
            self,
            "Only owners can remove employees.\nPlease verify your identity to continue.",
        )
        root.addWidget(self._step1)

        # Step 2 — employee selection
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
        warn_ic.setPixmap(
            qta.icon("fa5s.exclamation-triangle", color="#B45309").pixmap(14, 14)
        )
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

        remove_btn = Btn("Remove Employee", "fa5s.trash-alt", "danger", size=46)
        remove_btn.clicked.connect(self._do_remove)
        s2.addWidget(remove_btn)

        root.addWidget(self._step2)
        self._dlg_pwd_field.setFocus()

    def _on_owner_verified(self):
        self._populate_employees()

    def _populate_employees(self):
        # Avoid duplicate signal connections and spurious emissions while repopulating.
        try:
            self._emp_combo.currentIndexChanged.disconnect(self._on_emp_selected)
        except TypeError:
            # Was not connected yet; ignore.
            pass

        self._emp_combo.blockSignals(True)
        self._emp_combo.clear()
        employees = get_employees()
        if not employees:
            self._form_error.setText("No employees to remove.")
            self._form_error.setVisible(True)
            self._emp_combo.blockSignals(False)
            return
        for emp in employees:
            self._emp_combo.addItem(emp["full_name"], emp)
        self._emp_combo.blockSignals(False)
        self._emp_combo.currentIndexChanged.connect(self._on_emp_selected)
        self._on_emp_selected()

    def _on_emp_selected(self, _index=0):
        emp = self._emp_combo.currentData()
        if emp:
            self._warn_lbl.setText(
                f"This will permanently remove \"{emp['full_name']}\" from the system."
            )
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


# ─────────────────────────────────────────────────────────────
#  LOGIN SCREEN  (redesigned — split panel)
# ─────────────────────────────────────────────────────────────


class LoginScreen(QWidget):
    """
    Full-screen split-panel login widget.

    Left  → brand hero (_BrandPanel, navy gradient)
    Right → user card selector + password auth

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
        self._user_cards: list[_UserCard] = []
        self._add_card: QPushButton | None = None
        self._blur_effect = None
        self._build_ui()
        self._load_users()

    def show_dialog(self, dialog: QDialog):
        """Show a dialog with blur effect on the login screen."""
        # Apply blur to this widget before showing dialog
        self._blur_effect = QGraphicsBlurEffect()
        self._blur_effect.setBlurRadius(2)
        self._blur_effect.setBlurHints(QGraphicsBlurEffect.BlurHint.QualityHint)
        self.setGraphicsEffect(self._blur_effect)
        dialog.exec()
        # Remove blur after dialog closes
        self.setGraphicsEffect(None)
        self._blur_effect = None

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
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self._cards_scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self._cards_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._cards_scroll.setFixedHeight(212)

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
        self._auth_panel.setMinimumWidth(400)
        self._auth_panel.setMaximumWidth(520)
        auth_lay = QVBoxLayout(self._auth_panel)
        auth_lay.setContentsMargins(0, 0, 0, 0)
        auth_lay.setSpacing(12)

        # Selected user greeting
        self._greeting_lbl = QLabel("")
        self._greeting_lbl.setObjectName("auth_greeting")
        self._greeting_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        auth_lay.addWidget(self._greeting_lbl)

        auth_lay.addSpacing(8)

        # Password input
        self._pwd_input = _PasswordInput()
        self._pwd_input.submitted.connect(self._try_login)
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
        self._add_card.setFixedSize(168, 196)
        self._add_card.setCursor(Qt.CursorShape.PointingHandCursor)

        add_lay = QVBoxLayout(self._add_card)
        add_lay.setContentsMargins(14, 22, 14, 20)
        add_lay.setSpacing(12)
        add_lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        plus_wrap = QWidget()
        plus_wrap.setObjectName("auth_add_icon_wrap")
        plus_wrap.setFixedSize(72, 72)
        pw = QVBoxLayout(plus_wrap)
        pw.setContentsMargins(0, 0, 0, 0)
        plus_ic = QLabel()
        plus_ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
        plus_ic.setPixmap(qta.icon("fa5s.plus", color=_TEXT_MUTED).pixmap(30, 30))
        pw.addWidget(plus_ic, alignment=Qt.AlignmentFlag.AlignCenter)
        add_lay.addWidget(plus_wrap, alignment=Qt.AlignmentFlag.AlignCenter)

        add_lbl = QLabel("Add Employee")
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
        self._pwd_input.clear()

        self._greeting_lbl.setText(f"Hello, {selected.user['full_name']}")
        self._auth_panel.setVisible(True)
        self._pwd_input.focus()

    def _deselect_user(self):
        """Clear selection and return to user card picker."""
        for card in self._user_cards:
            card.setChecked(False)
        self._selected_user = None
        self._auth_panel.setVisible(False)
        self._error_lbl.setVisible(False)
        self._pwd_input.clear()

    def _try_login(self, value: str):
        if self._selected_user is None:
            return

        username = (
            self._selected_user.get("username")
            or self._selected_user.get("full_name").split()[0].lower()
        )
        verified_user = _verify_login(username, value)

        if verified_user:
            # Map API 'id' to 'user_id' for Session compatibility
            verified_user["user_id"] = verified_user["id"]
            Session.login(verified_user)
            self.login_success.emit(verified_user)
        else:
            self._pwd_input.clear()
            self._error_lbl.setText("Incorrect password. Please try again.")
            self._error_lbl.setVisible(True)

    # ── Employee Management ────────────────────────────────────

    def _open_employee_management(self):
        dlg = _EmployeeManagementDialog(self)
        dlg.action_completed.connect(self.reload_users)
        self.show_dialog(dlg)

    def _open_add_employee(self):
        dlg = _AddEmployeeDialog(self)
        dlg.employee_added.connect(self.reload_users)
        self.show_dialog(dlg)

    # ── Public ─────────────────────────────────────────────────

    def reset(self):
        for card in self._user_cards:
            card.setChecked(False)
        self._selected_user = None
        self._auth_panel.setVisible(False)
        self._error_lbl.setVisible(False)
        self._pwd_input.clear()
