"""
Cleaning Queue View
===================
Track pieces currently being cleaned or awaiting cleaning.

Uses the shared widget library:
  - DataTable / TableRow for the table
  - CleaningActions for row action buttons
  - StatusBadge for status pills (Cleaning / Available)
  - EmptyState for no-data / no-results states
  - StatsBar / StatChip for the summary strip
  - Filter tabs styled with #res_filter_tab

Note: Search is handled externally by the TopBar widget.
      Call filter_by_text(text) to push search queries into this view.
"""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QButtonGroup, QPushButton, QSizePolicy,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCursor

from ui.widgets.action_buttons import CleaningActions
from ui.widgets.data_table import DataTable, StatsBar
from ui.widgets.status_badge import StatusBadge

# ── Sample data (TODO: wire to API) ────────────────────────────────────────
SAMPLE_ACTIVE: list[dict] = [
    {
        "id": "s1v46",
        "series": "Classic Navy Blue",
        "started": "02/28 09:30",
        "expected": "02/28 15:30",
        "remaining": "3 hrs 12 min",
        "status": "cleaning",
    },
    {
        "id": "s3p12",
        "series": "Luxury Black Eve",
        "started": "02/28 10:00",
        "expected": "02/28 16:00",
        "remaining": "2 hrs 45 min",
        "status": "cleaning",
    },
    {
        "id": "s7v03",
        "series": "Modern Gray",
        "started": "02/28 11:15",
        "expected": "02/28 17:15",
        "remaining": "4 hrs 00 min",
        "status": "cleaning",
    },
    {
        "id": "s2p08",
        "series": "Charcoal Classic",
        "started": "02/28 08:00",
        "expected": "02/28 14:00",
        "remaining": "0 hrs 48 min",
        "status": "cleaning",
    },
]

SAMPLE_COMPLETED: list[dict] = [
    {
        "id": "s1p46",
        "series": "Classic Navy Blue",
        "started": "02/27 09:00",
        "completed": "02/27 14:30",
        "duration": "5 hrs 30 min",
        "status": "available",
    },
    {
        "id": "s5v11",
        "series": "Slim Fit White",
        "started": "02/27 10:00",
        "completed": "02/27 15:00",
        "duration": "5 hrs 00 min",
        "status": "available",
    },
    {
        "id": "s9p22",
        "series": "Brown Derby",
        "started": "02/27 11:30",
        "completed": "02/27 16:45",
        "duration": "5 hrs 15 min",
        "status": "available",
    },
    {
        "id": "s4v17",
        "series": "Charcoal Classic",
        "started": "02/27 08:15",
        "completed": "02/27 13:00",
        "duration": "4 hrs 45 min",
        "status": "available",
    },
    {
        "id": "s6p05",
        "series": "Modern Gray",
        "started": "02/27 07:30",
        "completed": "02/27 12:45",
        "duration": "5 hrs 15 min",
        "status": "available",
    },
    {
        "id": "s8v33",
        "series": "Luxury Black Eve",
        "started": "02/27 09:45",
        "completed": "02/27 15:30",
        "duration": "5 hrs 45 min",
        "status": "available",
    },
]


class CleaningQueueView(QWidget):
    """Cleaning queue section with active and completed tables.

    Uses shared DataTable widgets, StatsBar, StatusBadge, CleaningActions.
    Search is driven externally via filter_by_text() from the TopBar.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("view_content")

        self._active_items: list[dict] = list(SAMPLE_ACTIVE)
        self._completed_items: list[dict] = list(SAMPLE_COMPLETED)
        self._active_filter = "all"
        self._search_text = ""

        self._build_ui()
        self._apply_filters()

    # ────────────────────────────────────────────────────────────
    #  UI BUILD
    # ────────────────────────────────────────────────────────────

    def _build_ui(self):
        root = QVBoxLayout(self)
        self._root_layout = root
        root.setContentsMargins(32, 24, 32, 32)
        root.setSpacing(0)

        # ── Header (placeholder for future buttons) ────────────
        root.addWidget(self._build_header())
        root.addSpacing(20)

        # ── Stats bar ──────────────────────────────────────────
        root.addWidget(self._build_stats_bar())
        root.addSpacing(16)

        # ── Filter tabs ────────────────────────────────────────
        root.addWidget(self._build_filter_bar())
        root.addSpacing(20)

        # ── Active section ─────────────────────────────────────
        self._active_section = QWidget()
        active_lay = QVBoxLayout(self._active_section)
        active_lay.setContentsMargins(0, 0, 0, 0)
        active_lay.setSpacing(0)

        self._active_label = QLabel("Active — In Progress")
        self._active_label.setObjectName("section_title")
        active_lay.addWidget(self._active_label)
        active_lay.addSpacing(8)

        self._active_table = DataTable()
        self._active_table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self._active_table.set_header([
            ("Piece ID", 1),
            ("Series", 3),
            ("Started At", 2),
            ("Expected Ready", 2),
            ("Time Remaining", 2),
            ("Actions", 3),
        ])
        self._active_table.setMinimumHeight(300)
        active_lay.addWidget(self._active_table, 1)

        root.addWidget(self._active_section)

        self._between_sections_spacer = QWidget()
        self._between_sections_spacer.setFixedHeight(24)
        root.addWidget(self._between_sections_spacer)

        # ── Completed section ──────────────────────────────────
        self._completed_section = QWidget()
        done_lay = QVBoxLayout(self._completed_section)
        done_lay.setContentsMargins(0, 0, 0, 0)
        done_lay.setSpacing(0)

        self._done_label = QLabel("Completed Today")
        self._done_label.setObjectName("section_title")
        done_lay.addWidget(self._done_label)
        done_lay.addSpacing(8)

        self._completed_table = DataTable()
        self._completed_table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self._completed_table.set_header([
            ("Piece ID", 1),
            ("Series", 3),
            ("Started At", 2),
            ("Completed At", 2),
            ("Duration", 2),
            ("Status", 2),
        ])
        self._completed_table.setMinimumHeight(300)
        done_lay.addWidget(self._completed_table, 1)

        root.addWidget(self._completed_section, 1)

    def _set_active_table_compact(self, compact: bool):
        """
        When both sections are visible we keep the active table compact.
        When it's the only visible section we let it expand to fill the page.
        """
        if compact:
            self._active_table.setFixedHeight(300)
            self._active_table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        else:
            self._active_table.setMinimumHeight(300)
            self._active_table.setMaximumHeight(16777215)
            self._active_table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    # ── Header ──

    def _build_header(self) -> QWidget:
        w = QWidget()
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)
        lay.addStretch()
        return w

    # ── Stats Bar ──

    def _build_stats_bar(self) -> QWidget:
        self._stats = StatsBar()
        self._stats.add_stat("in_cleaning", "#9C27B0", "In Cleaning")
        self._stats.add_stat("ready_soon",  "#F57C00", "Ready Soon")
        self._stats.add_stat("completed",   "#28A745", "Completed Today")
        return self._stats

    # ── Filter Tabs ──

    def _build_filter_bar(self) -> QWidget:
        w = QWidget()
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        self._tab_group = QButtonGroup(self)
        self._tab_group.setExclusive(True)
        self._tabs: dict[str, QPushButton] = {}

        for key, label in [("all", "All"), ("active", "In Progress"), ("completed", "Completed")]:
            btn = QPushButton(f"  {label}  ")
            btn.setCheckable(True)
            btn.setObjectName("res_filter_tab")
            btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            btn.clicked.connect(lambda checked, k=key: self._on_filter_tab(k))
            self._tab_group.addButton(btn)
            self._tabs[key] = btn
            lay.addWidget(btn)

        self._tabs["all"].setChecked(True)
        lay.addStretch()
        return w

    # ────────────────────────────────────────────────────────────
    #  EVENTS
    # ────────────────────────────────────────────────────────────

    def _on_filter_tab(self, key: str):
        self._active_filter = key
        self._apply_filters()

    def _on_view_piece(self, piece_id: str):
        print(f"[CleaningQueueView] view piece: {piece_id}")

    def _on_mark_complete(self, piece_id: str):
        print(f"[CleaningQueueView] mark complete: {piece_id}")

    def _on_mark_damaged(self, piece_id: str):
        print(f"[CleaningQueueView] mark damaged: {piece_id}")

    # ────────────────────────────────────────────────────────────
    #  FILTERING + TABLE REFRESH
    # ────────────────────────────────────────────────────────────

    def _apply_filters(self):
        """Rebuild table rows based on active filter + search text."""
        query = self._search_text.lower()

        # Filter active items
        active = list(self._active_items)
        completed = list(self._completed_items)

        if query:
            active = [
                i for i in active
                if query in i["id"].lower()
                or query in i["series"].lower()
            ]
            completed = [
                i for i in completed
                if query in i["id"].lower()
                or query in i["series"].lower()
            ]

        # Update stats
        self._stats.set_value("in_cleaning", len(self._active_items))
        ready_soon = sum(1 for i in self._active_items if "0 hrs" in i.get("remaining", ""))
        self._stats.set_value("ready_soon", ready_soon)
        self._stats.set_value("completed", len(self._completed_items))

        # Determine visibility based on filter
        show_active = self._active_filter in ("all", "active")
        show_completed = self._active_filter in ("all", "completed")

        # Toggle sections + stretch so the visible table fills the page
        self._active_section.setVisible(show_active)
        self._completed_section.setVisible(show_completed)
        self._between_sections_spacer.setVisible(show_active and show_completed)

        if show_active and show_completed:
            self._set_active_table_compact(True)
            self._root_layout.setStretchFactor(self._active_section, 0)
            self._root_layout.setStretchFactor(self._completed_section, 1)
        elif show_active:
            self._set_active_table_compact(False)
            self._root_layout.setStretchFactor(self._active_section, 1)
            self._root_layout.setStretchFactor(self._completed_section, 0)
        elif show_completed:
            self._set_active_table_compact(True)
            self._root_layout.setStretchFactor(self._active_section, 0)
            self._root_layout.setStretchFactor(self._completed_section, 1)

        # Rebuild active table
        self._active_table.clear_rows()

        if show_active:
            if not active:
                self._active_table.show_empty("no_cleaning")
            else:
                for item in active:
                    self._add_active_row(item)

        # Rebuild completed table
        self._completed_table.clear_rows()

        if show_completed:
            if not completed:
                self._completed_table.show_empty("no_cleaning")
            else:
                for item in completed:
                    self._add_completed_row(item)

    def _add_active_row(self, item: dict):
        """Add a single active-cleaning row to the active DataTable."""
        pid = item["id"]

        # Action buttons
        actions = CleaningActions()
        actions.view.connect(lambda _pid=pid: self._on_view_piece(_pid))
        actions.complete.connect(lambda _pid=pid: self._on_mark_complete(_pid))
        actions.damaged.connect(lambda _pid=pid: self._on_mark_damaged(_pid))

        self._active_table.add_row([
            (pid, 1),
            (item["series"], 3),
            (item["started"], 2),
            (item["expected"], 2),
            (item["remaining"], 2),
            (actions, 3),
        ])

    def _add_completed_row(self, item: dict):
        """Add a single completed row to the completed DataTable."""
        badge = StatusBadge(item.get("status", "available"))

        self._completed_table.add_row([
            (item["id"], 1),
            (item["series"], 3),
            (item["started"], 2),
            (item.get("completed", "—"), 2),
            (item.get("duration", "—"), 2),
            (badge, 2),
        ])

    # ────────────────────────────────────────────────────────────
    #  PUBLIC API (called by TopBar search via MainWindow)
    # ────────────────────────────────────────────────────────────

    def filter_by_text(self, text: str):
        """Called by MainWindow when TopBar search changes."""
        self._search_text = text.strip()
        self._apply_filters()

    def refresh(self):
        """Reload data from backend. TODO: wire to API."""
        self._apply_filters()
