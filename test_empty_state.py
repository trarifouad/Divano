"""
test_empty_state.py
-------------------
Run with: python test_empty_state.py
"""

import sys
from PyQt6.QtWidgets import QApplication

app = QApplication(sys.argv)

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QLabel, QLineEdit,
)
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt

from ui.widgets.action_buttons import Btn
from ui.widgets.empty_state import EmptyState, PRESET_STATES


class TestWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("EmptyState — Test")
        self.setStyleSheet("background: #F5F5F5;")
        self.setMinimumSize(700, 520)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        tabs = QTabWidget()
        tabs.setFont(QFont("Segoe UI", 10))
        tabs.setStyleSheet("""
            QTabWidget::pane { border: none; background: white; }
            QTabBar::tab {
                padding: 8px 16px;
                font-size: 11px;
                color: #6C757D;
                border: none;
                border-bottom: 2px solid transparent;
            }
            QTabBar::tab:selected {
                color: #1C2C55;
                border-bottom: 2px solid #1C2C55;
                font-weight: bold;
            }
        """)

        tabs.addTab(self._tab_all_presets(),   "All Presets")
        tabs.addTab(self._tab_dynamic(),       "Dynamic set_state()")
        tabs.addTab(self._tab_custom(),        "Custom")
        tabs.addTab(self._tab_action_signal(), "Action Signal")

        layout.addWidget(tabs)

    # ── Tab 1: All presets ─────────────────────────────────────────────────
    def _tab_all_presets(self):
        widget = QWidget()
        widget.setStyleSheet("background: white;")

        inner_tabs = QTabWidget()
        inner_tabs.setFont(QFont("Segoe UI", 9))

        for preset in PRESET_STATES:
            tab = QWidget()
            tab.setStyleSheet("background: white;")
            vlay = QVBoxLayout(tab)
            e = EmptyState(preset=preset)
            e.action_clicked.connect(lambda p=preset: print(f"✅ action_clicked: preset='{p}'"))
            vlay.addWidget(e)
            inner_tabs.addTab(tab, preset.replace("no_", "").replace("_", " ").title())

        vlay = QVBoxLayout(widget)
        vlay.setContentsMargins(0, 0, 0, 0)
        vlay.addWidget(inner_tabs)
        return widget

    # ── Tab 2: Dynamic set_state() ─────────────────────────────────────────
    def _tab_dynamic(self):
        widget = QWidget()
        widget.setStyleSheet("background: white;")
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        # Controls
        ctrl = QHBoxLayout()
        ctrl.setSpacing(8)

        self._dynamic_empty = EmptyState(preset="no_costumes")

        for label, preset in [
            ("Costumes",     "no_costumes"),
            ("Search",       "search"),
            ("Filter",       "filter"),
            ("Error",        "error"),
            ("Cleaning",     "no_cleaning"),
        ]:
            btn = Btn(label, "fa5s.sync-alt", "secondary", size=32)
            btn.clicked.connect(lambda checked=False, p=preset: self._switch_state(p))
            ctrl.addWidget(btn)

        ctrl.addStretch()
        layout.addLayout(ctrl)

        # Query input for search state
        row = QHBoxLayout()
        row.setSpacing(8)
        lbl = QLabel("Search query (for 'search' state):")
        lbl.setStyleSheet("color: #6C757D; font-size: 12px; background: transparent;")
        self._query_input = QLineEdit()
        self._query_input.setPlaceholderText("e.g. navy blue")
        self._query_input.setFixedHeight(32)
        self._query_input.setStyleSheet(
            "border: 1px solid #DEE2E6; border-radius: 6px;"
            "padding: 0 10px; font-size: 12px;"
        )
        row.addWidget(lbl)
        row.addWidget(self._query_input)
        row.addStretch()
        layout.addLayout(row)

        layout.addWidget(self._dynamic_empty)
        return widget

    def _switch_state(self, preset):
        query = self._query_input.text().strip()
        self._dynamic_empty.set_state(preset, query=query)
        print(f"✅ set_state('{preset}', query='{query}')")

    # ── Tab 3: Custom ──────────────────────────────────────────────────────
    def _tab_custom(self):
        widget = QWidget()
        widget.setStyleSheet("background: white;")
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        lbl = QLabel("Custom icon, title, message and action:")
        lbl.setStyleSheet("color: #6C757D; font-size: 12px; background: transparent;")
        layout.addWidget(lbl)

        e = EmptyState(
            icon="fa5s.calendar-times",
            title="No Reservations This Week",
            message="There are no pickups or returns scheduled for this week. "
                    "Check the calendar for upcoming reservations.",
            action_text="View Calendar",
            action_icon="fa5s.calendar-alt",
            action_callback=lambda: print("✅ custom action_callback fired"),
        )
        layout.addWidget(e)
        return widget

    # ── Tab 4: Action signal ───────────────────────────────────────────────
    def _tab_action_signal(self):
        widget = QWidget()
        widget.setStyleSheet("background: white;")
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        # Result label
        self._signal_result = QLabel("→ Click the button in the empty state below")
        self._signal_result.setFont(QFont("Segoe UI", 11))
        self._signal_result.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._signal_result.setStyleSheet(
            "color: #6C757D; background: white; border: 1px solid #DEE2E6;"
            "border-radius: 6px; padding: 10px 16px;"
        )
        layout.addWidget(self._signal_result)

        # Empty state wired to signal
        e = EmptyState(preset="no_clients")
        e.action_clicked.connect(self._on_signal_fired)
        layout.addWidget(e)

        # set_action_enabled demo
        row = QHBoxLayout()
        row.setSpacing(8)
        enable_btn  = Btn("Enable Action",  "fa5s.check",    "success",  size=32)
        disable_btn = Btn("Disable Action", "fa5s.ban",      "secondary",size=32)
        enable_btn.clicked.connect(lambda: (
            e.set_action_enabled(True),
            self._signal_result.setText("→ Button enabled"),
            self._signal_result.setStyleSheet(
                "color: #6C757D; background: white; border: 1px solid #DEE2E6;"
                "border-radius: 6px; padding: 10px 16px;"
            )
        ))
        disable_btn.clicked.connect(lambda: (
            e.set_action_enabled(False),
            self._signal_result.setText("→ Button disabled"),
            self._signal_result.setStyleSheet(
                "color: #6C757D; background: #F8F9FA; border: 1px solid #DEE2E6;"
                "border-radius: 6px; padding: 10px 16px;"
            )
        ))
        row.addWidget(enable_btn)
        row.addWidget(disable_btn)
        row.addStretch()
        layout.addLayout(row)

        return widget

    def _on_signal_fired(self):
        self._signal_result.setText("✅  action_clicked signal received!")
        self._signal_result.setStyleSheet(
            "color: #28A745; background: #F0FFF4; border: 1px solid #28A745;"
            "border-radius: 6px; padding: 10px 16px; font-weight: 600;"
        )
        print("✅ action_clicked signal received")


window = TestWindow()
window.show()
sys.exit(app.exec())