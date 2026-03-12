"""
empty_state.py
--------------
Reusable empty state placeholder shown when a table has no data.
Displayed when: no series exist, search returns nothing, or a filter gives 0 results.

Usage:
    # Basic empty state
    empty = EmptyState(
        icon="fa5s.box-open",
        title="No Costumes Yet",
        message="Start by adding your first costume series.",
        action_text="Add Costume Series",
        action_icon="fa5s.plus-circle",
        action_callback=self.open_add_series_dialog
    )
    layout.addWidget(empty)

    # Search empty state (no action button)
    empty = EmptyState(
        icon="fa5s.search",
        title="No Results Found",
        message='No pieces match your search for "s15v46".',
    )

    # Change state dynamically
    empty.set_state("search", query="navy")
"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
import qtawesome as qta

from ui.widgets.action_buttons import Btn


# ── Preset states ───────────────────────────────────────────────────────────
PRESET_STATES = {
    "no_costumes": {
        "icon": "fa5s.tshirt",
        "title": "No Costume Series Yet",
        "message": "Start by adding your first costume series.",
        "action_text": "Add Costume Series",
        "action_icon": "fa5s.plus-circle",
    },
    "no_chemises": {
        "icon": "fa5s.tshirt",
        "title": "No Chemises Yet",
        "message": "Start by adding your first shirt model.",
        "action_text": "Add Chemise",
        "action_icon": "fa5s.plus-circle",
    },
    "no_chaussures": {
        "icon": "fa5s.shoe-prints",
        "title": "No Shoes Yet",
        "message": "Start by adding your first shoe model.",
        "action_text": "Add Chaussures",
        "action_icon": "fa5s.plus-circle",
    },
    "no_accessoires": {
        "icon": "fa5s.star",
        "title": "No Accessories Yet",
        "message": "Add bow ties, ties, or flowers to your inventory.",
        "action_text": "Add Accessoire",
        "action_icon": "fa5s.plus-circle",
    },
    "no_pieces": {
        "icon": "fa5s.tags",
        "title": "No Pieces in This Series",
        "message": "This series has no individual pieces yet.",
        "action_text": "Add Pieces",
        "action_icon": "fa5s.plus",
    },
    "search": {
        "icon": "fa5s.search",
        "title": "No Results Found",
        "message": "No pieces match your search. Try different keywords.",
        "action_text": None,
        "action_icon": None,
    },
    "filter": {
        "icon": "fa5s.filter",
        "title": "No Matching Items",
        "message": "No items match the selected filters.",
        "action_text": "Clear Filters",
        "action_icon": "fa5s.times",
    },
    "no_clients": {
        "icon": "fa5s.user-friends",
        "title": "No Clients Yet",
        "message": "Add your first client to get started.",
        "action_text": "Add Client",
        "action_icon": "fa5s.user-plus",
    },
    "no_reservations": {
        "icon": "fa5s.calendar-times",
        "title": "No Reservations",
        "message": "No reservations found ",
        "action_text": None,
        "action_icon": None,
    },
    "no_payments": {
        "icon": "fa5s.money-bill-wave",
        "title": "No Payments Yet",
        "message": "No payments have been recorded for this reservation.",
        "action_text": "Record Payment",
        "action_icon": "fa5s.plus",
    },
    "no_cleaning": {
        "icon": "fa5s.broom",
        "title": "Cleaning Queue Empty",
        "message": "No pieces are currently in the cleaning queue.",
        "action_text": None,
        "action_icon": None,
    },
    "no_finances": {
        "icon": "fa5s.wallet",
        "title": "No Transactions Yet",
        "message": "Income from reservations and expenses will appear here.",
        "action_text": "Add Expense",
        "action_icon": "fa5s.minus-circle",
    },
    "error": {
        "icon": "fa5s.exclamation-circle",
        "title": "Failed to Load Data",
        "message": "Something went wrong. Please try again.",
        "action_text": "Retry",
        "action_icon": "fa5s.redo",
    },
}


class EmptyState(QWidget):
    """
    Centered empty state widget with icon, title, message, and optional action button.

    Signals:
        action_clicked: Emitted when the action button is clicked
    """

    action_clicked = pyqtSignal()

    def __init__(
        self,
        icon: str = "fa5s.inbox",
        title: str = "Nothing Here",
        message: str = "No data to display.",
        action_text: str = None,
        action_icon: str = "fa5s.plus",
        action_callback=None,
        preset: str = None,
        parent=None,
    ):
        super().__init__(parent)

        # Override with preset if given
        if preset and preset in PRESET_STATES:
            p = PRESET_STATES[preset]
            icon        = p["icon"]
            title       = p["title"]
            message     = p["message"]
            action_text = p["action_text"]
            action_icon = p["action_icon"]

        self._action_callback = action_callback
        self._action_btn = None
        self._build_ui(icon, title, message, action_text, action_icon)

    def _build_ui(self, icon, title, message, action_text, action_icon):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 0, 40, 0)
        layout.setSpacing(0)
        layout.addStretch(1)  

        # ── Icon ───────────────────────────────────────────────
        icon_label = QLabel()
        icon_label.setObjectName("empty_icon")
        icon_label.setPixmap(qta.icon(icon, color="#CED4DA").pixmap(64, 64))
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_label)

        layout.addSpacing(8)

        # ── Title ──────────────────────────────────────────────
        title_label = QLabel(title)
        title_label.setObjectName("empty_title")
        title_label.setFont(QFont("Poppins", 15, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        layout.addSpacing(4)

        # ── Message ────────────────────────────────────────────
        msg_label = QLabel(message)
        msg_label.setObjectName("empty_msg")
        msg_label.setFont(QFont("Poppins", 11))
        msg_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        msg_label.setWordWrap(True)
        msg_label.setMaximumWidth(600)
        msg_label.setMinimumHeight(40)
        layout.addWidget(msg_label, alignment=Qt.AlignmentFlag.AlignCenter)

        # ── Action button (optional) ───────────────────────────
        if action_text:
            layout.addSpacing(8)
            self._action_btn = Btn(action_text, action_icon or "fa5s.plus", "primary")
            self._action_btn.clicked.connect(self._on_action)
            layout.addWidget(self._action_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        
        layout.addStretch(1)

    def _on_action(self):
        self.action_clicked.emit()
        if self._action_callback:
            self._action_callback()

    def set_state(self, preset: str, query: str = ""):
        """Dynamically switch to a preset state."""
        if preset not in PRESET_STATES:
            return

        p = PRESET_STATES[preset]
        message = p["message"]
        if query and preset == "search":
            message = f'No results found for "{query}". Try different keywords.'

        # Clear layout and rebuild
        while self.layout().count():
            item = self.layout().takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        self._build_ui(p["icon"], p["title"], message, p["action_text"], p["action_icon"])

    def set_action_enabled(self, enabled: bool):
        """Enable or disable the action button."""
        if self._action_btn:
            self._action_btn.setEnabled(enabled)


# ── Quick demo ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication, QTabWidget

    app = QApplication(sys.argv)

    from ui.widgets.action_buttons import Btn

    window = QWidget()
    window.setWindowTitle("EmptyState — Demo")
    window.setStyleSheet("background: #F8F9FA;")

    tabs = QTabWidget(window)
    tabs.setFont(QFont("Poppins", 10))

    for label, preset in [
        ("Costumes",     "no_costumes"),
        ("Chemises",     "no_chemises"),
        ("Chaussures",   "no_chaussures"),
        ("Accessories",  "no_accessoires"),
        ("Pieces",       "no_pieces"),
        ("Clients",      "no_clients"),
        ("Reservations", "no_reservations"),
        ("Payments",     "no_payments"),
        ("Cleaning",     "no_cleaning"),
        ("Search",       "search"),
        ("Filter",       "filter"),
        ("Error",        "error"),
    ]:
        tab = QWidget()
        tab.setStyleSheet("background: white;")
        layout = QVBoxLayout(tab)
        e = EmptyState(preset=preset)
        e.action_clicked.connect(lambda p=preset: print(f"Action clicked: {p}"))
        layout.addWidget(e)
        tabs.addTab(tab, label)

    outer = QVBoxLayout(window)
    outer.setContentsMargins(0, 0, 0, 0)
    outer.addWidget(tabs)

    window.resize(600, 420)
    window.show()
    sys.exit(app.exec())