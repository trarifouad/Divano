"""
Inventory View — Series List
Browse costume series and their pieces.
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFrame, QPushButton, QSizePolicy, QScrollArea
)
from PyQt6.QtCore import Qt


class SeriesListView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("view_content")
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(16)

        # ── Toolbar ────────────────────────────────────────────────
        toolbar = QHBoxLayout()
        toolbar.addStretch()

        add_piece_btn = QPushButton("＋  Add Piece")
        add_piece_btn.setObjectName("secondary_btn")
        add_piece_btn.setFixedHeight(40)
        toolbar.addWidget(add_piece_btn)

        add_series_btn = QPushButton("＋  Add Series")
        add_series_btn.setObjectName("primary_btn")
        add_series_btn.setFixedHeight(40)
        toolbar.addWidget(add_series_btn)

        root.addLayout(toolbar)

        # ── Tabs: Series | Pieces ──────────────────────────────────
        tabs = QHBoxLayout()
        tabs.setSpacing(0)
        for text in ["Series", "All Pieces"]:
            btn = QPushButton(text)
            btn.setObjectName("tab_btn")
            btn.setFixedHeight(38)
            btn.setCheckable(True)
            tabs.addWidget(btn)
        tabs.addStretch()

        # Filter chips
        for text in ["All Types", "2-Piece", "3-Piece"]:
            btn = QPushButton(text)
            btn.setObjectName("filter_tab_btn")
            btn.setFixedHeight(34)
            btn.setCheckable(True)
            tabs.addWidget(btn)

        root.addLayout(tabs)

        # ── Stat strip ─────────────────────────────────────────────
        stats = QHBoxLayout()
        stats.setSpacing(12)
        for label in ["Total Series: —", "Total Pieces: —",
                      "Available: —", "Rented: —", "Cleaning: —", "Damaged: —"]:
            chip = QLabel(label)
            chip.setObjectName("stat_chip")
            stats.addWidget(chip)
        stats.addStretch()
        root.addLayout(stats)

        # ── Series card grid ───────────────────────────────────────
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setObjectName("card_scroll")

        grid_container = QWidget()
        grid_container.setObjectName("card_grid_container")
        grid = QHBoxLayout(grid_container)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(16)
        grid.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)

        for i in range(5):
            grid.addWidget(self._series_card(f"Series #{i+1}"))
        grid.addStretch()

        scroll.setWidget(grid_container)
        root.addWidget(scroll, stretch=1)

    # ── helpers ────────────────────────────────────────────────────

    def _series_card(self, name: str) -> QFrame:
        card = QFrame()
        card.setObjectName("series_card")
        card.setFixedSize(200, 260)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        photo = QLabel("🖼")
        photo.setObjectName("series_card_photo")
        photo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        photo.setFixedHeight(120)
        layout.addWidget(photo)

        name_lbl = QLabel(name)
        name_lbl.setObjectName("series_card_name")
        layout.addWidget(name_lbl)

        info = QLabel("Navy Blue · 3-Piece\n— Available / — Total")
        info.setObjectName("series_card_info")
        layout.addWidget(info)

        layout.addStretch()

        actions = QHBoxLayout()
        for text in ["View", "Edit"]:
            btn = QPushButton(text)
            btn.setObjectName("card_action_btn")
            btn.setFixedHeight(28)
            actions.addWidget(btn)
        layout.addLayout(actions)

        return card

    def filter_by_text(self, text: str):
        print(f"[SeriesListView] filter: {text!r}")