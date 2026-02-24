"""
TopBar widget - Reusable header for all views.

Height is controlled by the caller (MainWindow sets TOP_BAR_HEIGHT = 64).
"""
from PyQt6.QtWidgets import (QWidget, QHBoxLayout, QLabel, QLineEdit,
                              QPushButton, QFrame, QVBoxLayout)
from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QPixmap, QPainter

try:
    import qtawesome as qta
    QTAWESOME_AVAILABLE = True
except ImportError:
    QTAWESOME_AVAILABLE = False


# ── Notification Bell with badge ───────────────────────────────────────────

class _NotificationBell(QWidget):
    """
    Bell icon button with an optional red badge showing unread count.

    The badge is a child label positioned absolutely in the top-right corner
    of this widget, avoiding any layout-manager conflicts.

    Signals:
        clicked: emitted when the bell button is pressed
    """

    clicked = pyqtSignal()

    _BADGE_SIZE  = 18   # px — diameter of the badge circle
    _BTN_SIZE    = 40   # px — square size of the underlying button
    _WIDGET_SIZE = 46   # px — total widget size (button + badge overflow)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(self._WIDGET_SIZE, self._WIDGET_SIZE)

        # ── Button ──────────────────────────────────────────────
        self._btn = QPushButton(self)
        self._btn.setObjectName("icon_button")
        self._btn.setFixedSize(self._BTN_SIZE, self._BTN_SIZE)
        self._btn.move(0, self._WIDGET_SIZE - self._BTN_SIZE)   # bottom-left
        self._btn.setCursor(Qt.CursorShape.PointingHandCursor)

        if QTAWESOME_AVAILABLE:
            icon = qta.icon("fa5s.bell", color="#495057")
            self._btn.setIcon(icon)
            self._btn.setIconSize(QSize(18, 18))
        else:
            self._btn.setText("🔔")

        self._btn.clicked.connect(self.clicked)

        # ── Badge ───────────────────────────────────────────────
        self._badge = QLabel(self)
        self._badge.setFixedSize(self._BADGE_SIZE, self._BADGE_SIZE)
        # Place badge at top-right, overlapping button edge
        self._badge.move(self._WIDGET_SIZE - self._BADGE_SIZE, 0)
        self._badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._badge.setStyleSheet(f"""
            QLabel {{
                background: #DC3545;
                color: white;
                border-radius: {self._BADGE_SIZE // 2}px;
                font-size: 9px;
                font-weight: 700;
                font-family: Segoe UI;
            }}
        """)
        self._badge.hide()

    # ── Public API ──────────────────────────────────────────────

    def set_count(self, count: int):
        """
        Show / hide the badge and update its label.

        Args:
            count: number of unread notifications.
                   0 hides the badge; >99 shows "99+".
        """
        if count <= 0:
            self._badge.hide()
            return

        label = f"{min(count, 99)}{'+ ' if count > 99 else ''}"
        self._badge.setText(label.strip())
        self._badge.show()

    def count(self) -> int:
        """Return the currently displayed count, or 0 if badge is hidden."""
        if not self._badge.isVisible():
            return 0
        try:
            return int(self._badge.text().replace("+", ""))
        except ValueError:
            return 0


# ── TopBar ─────────────────────────────────────────────────────────────────

class TopBar(QWidget):
    """
    Professional top bar with search, notification bell (+ badge), and user profile.

    The widget does NOT set its own fixed height — the caller is responsible
    (MainWindow uses TOP_BAR_HEIGHT = 64).
    """

    # Signals
    search_changed       = pyqtSignal(str)
    notification_clicked = pyqtSignal()
    settings_clicked     = pyqtSignal()
    profile_clicked      = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("top_bar")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._build_ui()

    def _build_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(30, 8, 30, 8)
        main_layout.setSpacing(20)

        # ── LEFT: Page Title ────────────────────────────────────
        self.title_label = QLabel("Dashboard")
        self.title_label.setObjectName("page_title")
        self.title_label.setMinimumWidth(180)
        main_layout.addWidget(self.title_label)

        main_layout.addStretch()

        # ── CENTER: Search Bar ──────────────────────────────────
        self.search_container = QWidget()
        self.search_container.setObjectName("search_container")
        search_layout = QHBoxLayout(self.search_container)
        search_layout.setContentsMargins(15, 0, 15, 0)
        search_layout.setSpacing(8)

        search_icon = QLabel()
        search_icon.setObjectName("search_icon")
        if QTAWESOME_AVAILABLE:
            search_icon.setPixmap(
                qta.icon("fa5s.search", color="#0e3c63").pixmap(16, 16))
        else:
            search_icon.setText("🔍")
        search_layout.addWidget(search_icon)

        self.search_input = QLineEdit()
        self.search_input.setObjectName("search_input")
        self.search_input.setPlaceholderText("Search")
        self.search_input.setMinimumWidth(300)
        self.search_input.textChanged.connect(self.search_changed.emit)
        search_layout.addWidget(self.search_input)

        main_layout.addWidget(self.search_container)

        main_layout.addStretch()

        # ── RIGHT: Icon buttons ─────────────────────────────────
        icon_container = QWidget()
        icon_layout = QHBoxLayout(icon_container)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_layout.setSpacing(6)

        # Globe / settings button
        self.settings_btn = QPushButton()
        self.settings_btn.setObjectName("icon_button")
        self.settings_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.settings_btn.setFixedSize(40, 40)
        if QTAWESOME_AVAILABLE:
            self.settings_btn.setIcon(qta.icon("fa5s.globe", color="#495057"))
            self.settings_btn.setIconSize(QSize(18, 18))
        else:
            self.settings_btn.setText("🌐")
        self.settings_btn.clicked.connect(self.settings_clicked.emit)

        # Notification bell (with badge)
        self.notification_bell = _NotificationBell()
        self.notification_bell.clicked.connect(self.notification_clicked.emit)

        icon_layout.addWidget(self.settings_btn)
        icon_layout.addWidget(self.notification_bell)
        main_layout.addWidget(icon_container)

        # ── RIGHT: User Profile ─────────────────────────────────
        self.profile_container = QWidget()
        self.profile_container.setObjectName("profile_container")
        self.profile_container.setCursor(Qt.CursorShape.PointingHandCursor)
        profile_layout = QHBoxLayout(self.profile_container)
        profile_layout.setContentsMargins(10, 6, 10, 6)
        profile_layout.setSpacing(10)

        user_info_layout = QVBoxLayout()
        user_info_layout.setSpacing(2)

        self.user_name_label = QLabel("User Name")
        self.user_name_label.setObjectName("user_name")
        user_info_layout.addWidget(self.user_name_label)

        self.user_role_label = QLabel("Admin")
        self.user_role_label.setObjectName("user_role")
        user_info_layout.addWidget(self.user_role_label)

        profile_layout.addLayout(user_info_layout)

        # Chevron icon
        chevron = QLabel()
        if QTAWESOME_AVAILABLE:
            chevron.setPixmap(
                qta.icon("fa5s.chevron-down", color="#9ca3af").pixmap(10, 10))
        else:
            chevron.setText("▼")
        chevron.setStyleSheet("background: transparent;")
        profile_layout.addWidget(chevron)

        self.profile_picture = QLabel()
        self.profile_picture.setObjectName("profile_picture")
        self.profile_picture.setFixedSize(40, 40)
        self.profile_picture.setScaledContents(True)
        self._set_default_profile_picture()
        profile_layout.addWidget(self.profile_picture)

        self.profile_container.mousePressEvent = lambda e: self.profile_clicked.emit()
        main_layout.addWidget(self.profile_container)

    # ── Profile picture helpers ────────────────────────────────

    def _set_default_profile_picture(self):
        pixmap = QPixmap(40, 40)
        pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(Qt.GlobalColor.lightGray)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(0, 0, 40, 40)
        painter.end()

        self.profile_picture.setPixmap(pixmap)

    # ── Public API ─────────────────────────────────────────────

    def set_title(self, title: str):
        self.title_label.setText(title)

    def set_user_name(self, name: str):
        self.user_name_label.setText(name)

    def set_user_role(self, role: str):
        self.user_role_label.setText(role)

    def set_notification_count(self, count: int):
        """
        Update the notification badge count.

        Args:
            count: unread notification count. 0 hides the badge.
        """
        self.notification_bell.set_count(count)

    def set_profile_picture(self, image_path: str):
        try:
            pixmap = QPixmap(image_path)
            if pixmap.isNull():
                raise ValueError("Null pixmap")

            pixmap = pixmap.scaled(
                40, 40,
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            circular = QPixmap(40, 40)
            circular.fill(Qt.GlobalColor.transparent)

            painter = QPainter(circular)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setBrush(pixmap)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(0, 0, 40, 40)
            painter.end()

            self.profile_picture.setPixmap(circular)
        except Exception as e:
            print(f"Error loading profile picture: {e}")
            self._set_default_profile_picture()

    def hide_search(self):
        self.search_container.hide()

    def show_search(self):
        self.search_container.show()

    def set_search_placeholder(self, text: str):
        self.search_input.setPlaceholderText(text)