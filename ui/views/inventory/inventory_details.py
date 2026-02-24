"""
inventory_details.py
--------------------
Detail dialog for any inventory item.

For COSTUME SERIES: Tabbed view with:
  - Overview tab  → availability stats + series info + piece breakdown
  - Pieces tab    → searchable/filterable table of every piece
    (Pants show current length only — no match-priority suggestions)

For CHEMISE / CHAUSSURES / ACCESSOIRE: Overview + pieces table.
"""

from __future__ import annotations

import qtawesome as qta
from PyQt6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QScrollArea, QTabWidget, QComboBox,
    QLineEdit, QGridLayout, QSizePolicy, QSpinBox,
)
from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtGui import QFont, QColor, QPainter, QPainterPath, QCursor

from ui.widgets.action_buttons import Btn, IconBtn


# ─────────────────────────────────────────────
#  DESIGN TOKENS
# ─────────────────────────────────────────────

PRIMARY   = "#1C2C55"
ACCENT    = "#3B6DBF"
SUCCESS   = "#28A745"
DANGER    = "#DC3545"
WARNING   = "#FD7E14"
PURPLE    = "#9C27B0"
GRAY_600  = "#6C757D"
GRAY_200  = "#E5E7EB"
GRAY_100  = "#F8F9FA"
BG_WHITE  = "#FFFFFF"

_CONDITION_COLORS = {
    "new":     ("🟢", SUCCESS,  "#D4EDDA"),
    "good":    ("🟢", "#1A9E5C", "#D4EDDA"),
    "fair":    ("🟡", WARNING,  "#FFF3CD"),
    "damaged": ("🔴", DANGER,   "#F8D7DA"),
    "lost":    ("⚫", GRAY_600, "#E2E3E5"),
}

_STATUS_COLORS = {
    "available": (SUCCESS,  "#D4EDDA"),
    "reserved":  (WARNING,  "#FFF3CD"),
    "rented":    (DANGER,   "#F8D7DA"),
    "cleaning":  (PURPLE,   "#EDE7F6"),
    "damaged":   (GRAY_600, "#E2E3E5"),
}

_CAT_CFG = {
    "costume": {
        "icon":  "fa5s.tshirt",
        "color": "#1F4788",
        "label": "Costume Series",
        "grad":  "#1F4788",
    },
    "chemise": {
        "icon":  "fa5s.tshirt",
        "color": "#9C27B0",
        "label": "Chemise",
        "grad":  "#6A1B9A",
    },
    "chaussures": {
        "icon":  "fa5s.shoe-prints",
        "color": "#F57C00",
        "label": "Chaussures",
        "grad":  "#E65100",
    },
    "accessoire": {
        "icon":  "fa5s.star",
        "color": "#28A745",
        "label": "Accessoire",
        "grad":  "#1B5E20",
    },
}

_TYPE_ICONS = {
    "Vest":   ("fa5s.tshirt",      "#1F4788"),
    "Pants":  ("fa5s.grip-lines",  "#28A745"),
    "Jacket": ("fa5s.user-tie",    "#9C27B0"),
}


# ─────────────────────────────────────────────
#  SMALL REUSABLE WIDGETS
# ─────────────────────────────────────────────

class _AvailabilityBar(QWidget):
    """Painted progress bar showing available/total."""

    def __init__(self, available: int, total: int, parent=None):
        super().__init__(parent)
        self._available = available
        self._total = total
        self.setFixedHeight(32)
        self.setMinimumWidth(180)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, False)

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h, r = self.width(), self.height(), 7.0
        ratio = self._available / max(self._total, 1)

        if ratio >= 0.6:
            hex_ = SUCCESS
        elif ratio >= 0.2:
            hex_ = WARNING
        else:
            hex_ = DANGER

        cr, cg, cb = int(hex_[1:3], 16), int(hex_[3:5], 16), int(hex_[5:7], 16)

        bg = QPainterPath()
        bg.addRoundedRect(0, 0, float(w), float(h), r, r)
        painter.fillPath(bg, QColor(cr, cg, cb, 25))

        if ratio > 0:
            fw = max(float(w) * ratio, r * 2)
            fill = QPainterPath()
            fill.addRoundedRect(0, 0, fw, float(h), r, r)
            painter.fillPath(fill.intersected(bg), QColor(cr, cg, cb, 70))

        painter.setPen(QColor(cr, cg, cb).darker(140))
        painter.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter,
                         f"{self._available} available of {self._total}")
        painter.end()


def _pill(text: str, fg: str, bg: str, bold=True) -> QLabel:
    """Colored pill / badge label."""
    lbl = QLabel(text)
    weight = "700" if bold else "600"
    lbl.setStyleSheet(f"""
        QLabel {{
            color: {fg};
            background: {bg};
            border-radius: 10px;
            padding: 2px 10px;
            font-size: 11px;
            font-weight: {weight};
        }}
    """)
    lbl.setFixedHeight(22)
    lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
    return lbl


def _stat_chip(number: str, label: str, color: str) -> QFrame:
    """Mini stat card with a big number and small label."""
    card = QFrame()
    card.setObjectName("detail_stat_chip")
    lay = QVBoxLayout(card)
    lay.setContentsMargins(16, 14, 16, 14)
    lay.setSpacing(2)
    lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

    num = QLabel(number)
    num.setObjectName("detail_stat_num")
    num.setStyleSheet(f"color: {color};")
    num.setAlignment(Qt.AlignmentFlag.AlignCenter)
    lay.addWidget(num)

    lbl = QLabel(label)
    lbl.setObjectName("detail_stat_label")
    lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
    lay.addWidget(lbl)

    return card


def _section_title(text: str) -> QLabel:
    lbl = QLabel(text.upper())
    lbl.setObjectName("detail_section_title")
    return lbl


def _divider() -> QFrame:
    f = QFrame()
    f.setFrameShape(QFrame.Shape.HLine)
    f.setObjectName("detail_divider")
    f.setFixedHeight(1)
    return f


def _info_row(label: str, value: str, icon: str = "") -> QWidget:
    """Single label: value detail row."""
    row = QWidget()
    row.setObjectName("detail_info_row")
    lay = QHBoxLayout(row)
    lay.setContentsMargins(0, 5, 0, 5)
    lay.setSpacing(10)

    if icon:
        ico = QLabel()
        ico.setPixmap(qta.icon(icon, color=GRAY_600).pixmap(13, 13))
        ico.setFixedSize(15, 15)
        lay.addWidget(ico)

    lbl = QLabel(label)
    lbl.setObjectName("detail_info_label")
    lbl.setFixedWidth(110)
    lay.addWidget(lbl)

    val = QLabel(str(value) if value else "—")
    val.setObjectName("detail_info_value")
    val.setWordWrap(True)
    lay.addWidget(val, 1)
    return row


# ─────────────────────────────────────────────
#  PIECE EDIT DIALOG
# ─────────────────────────────────────────────

class _PieceEditDialog(QDialog):
    """Dialog to edit an individual piece's editable fields."""

    saved = pyqtSignal(dict)

    def __init__(self, piece: dict, category: str = "costume", parent=None):
        super().__init__(parent)
        self._piece = piece
        self._category = category
        self.setWindowTitle(f"Edit Piece — {piece.get('display_id', '')}")
        self.setWindowFlags(
            Qt.WindowType.Dialog |
            Qt.WindowType.WindowTitleHint |
            Qt.WindowType.WindowCloseButtonHint
        )
        self.setModal(True)
        self.setFixedWidth(420)
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Header ────────────────────────────────────────────
        header = QFrame()
        header.setObjectName("form_header")
        header.setFixedHeight(64)
        header.setStyleSheet(f"""
            QFrame#form_header {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {PRIMARY}, stop:1 #2A4070);
            }}
        """)
        h_lay = QHBoxLayout(header)
        h_lay.setContentsMargins(20, 0, 20, 0)
        h_lay.setSpacing(12)

        icon_lbl = QLabel()
        icon_lbl.setPixmap(qta.icon("fa5s.edit", color="white").pixmap(20, 20))
        h_lay.addWidget(icon_lbl)

        title = QLabel(f"Edit {self._piece.get('display_id', 'Piece')}")
        title.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: white; background: transparent;")
        h_lay.addWidget(title, 1)
        root.addWidget(header)

        # ── Form body ─────────────────────────────────────────
        body = QWidget()
        body.setObjectName("form_body")
        form = QVBoxLayout(body)
        form.setContentsMargins(24, 20, 24, 16)
        form.setSpacing(16)

        # Display ID (read-only)
        form.addWidget(self._field_label("Display ID"))
        id_lbl = QLabel(self._piece.get("display_id", "—"))
        id_lbl.setFont(QFont("Consolas", 12))
        id_lbl.setStyleSheet(f"color: {PRIMARY}; padding: 6px 0;")
        form.addWidget(id_lbl)

        # Piece type (read-only, costume only)
        if self._category == "costume":
            form.addWidget(self._field_label("Piece Type"))
            pt_lbl = QLabel(self._piece.get("piece_type", "—"))
            pt_lbl.setFont(QFont("Segoe UI", 12))
            pt_lbl.setStyleSheet("padding: 6px 0;")
            form.addWidget(pt_lbl)

        # Size (read-only)
        form.addWidget(self._field_label("Size"))
        sz_lbl = QLabel(str(self._piece.get("size", "—")))
        sz_lbl.setFont(QFont("Segoe UI", 12))
        sz_lbl.setStyleSheet("padding: 6px 0;")
        form.addWidget(sz_lbl)

        # Length (editable, pants only)
        if self._category == "costume" and self._piece.get("piece_type") == "Pants":
            form.addWidget(self._field_label("Length (cm)"))
            self._length_spin = QSpinBox()
            self._length_spin.setRange(60, 150)
            self._length_spin.setSuffix(" cm")
            self._length_spin.setFixedHeight(38)
            current = self._piece.get("length", self._piece.get("current_length", 100))
            self._length_spin.setValue(current if current else 100)
            form.addWidget(self._length_spin)

        # Quantity (editable, chemise/accessoire)
        if self._category in ("chemise", "accessoire"):
            form.addWidget(self._field_label("Quantity"))
            self._qty_spin = QSpinBox()
            self._qty_spin.setRange(0, 999)
            self._qty_spin.setSuffix(" pcs")
            self._qty_spin.setFixedHeight(38)
            self._qty_spin.setValue(self._piece.get("quantity", 1))
            form.addWidget(self._qty_spin)

        # Condition (editable)
        form.addWidget(self._field_label("Condition"))
        self._cond_combo = QComboBox()
        self._cond_combo.setFixedHeight(38)
        conditions = ["new", "good", "fair", "damaged"]
        self._cond_combo.addItems([c.capitalize() for c in conditions])
        current_cond = self._piece.get("condition", "good").lower()
        idx = conditions.index(current_cond) if current_cond in conditions else 1
        self._cond_combo.setCurrentIndex(idx)
        form.addWidget(self._cond_combo)


        form.addStretch()
        root.addWidget(body, 1)

        # ── Footer ────────────────────────────────────────────
        footer = QFrame()
        footer.setObjectName("detail_footer")
        footer.setFixedHeight(56)
        f_lay = QHBoxLayout(footer)
        f_lay.setContentsMargins(20, 0, 20, 0)
        f_lay.setSpacing(10)
        f_lay.addStretch()

        cancel_btn = Btn("Cancel", "fa5s.times", "secondary", size=36)
        cancel_btn.clicked.connect(self.reject)
        f_lay.addWidget(cancel_btn)

        save_btn = Btn("Save", "fa5s.save", "primary", size=36)
        save_btn.clicked.connect(self._on_save)
        f_lay.addWidget(save_btn)
        root.addWidget(footer)

    def _field_label(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Medium))
        lbl.setStyleSheet(f"color: {GRAY_600};")
        return lbl

    def _on_save(self):
        result = {
            "condition": self._cond_combo.currentText().lower(),
        }
        if hasattr(self, "_length_spin"):
            result["length"] = self._length_spin.value()
        if hasattr(self, "_qty_spin"):
            result["quantity"] = self._qty_spin.value()
        self.saved.emit(result)
        self.accept()


# ─────────────────────────────────────────────
#  PIECE ROW WIDGET
# ─────────────────────────────────────────────

class _PieceRow(QFrame):
    """One row in the pieces table — shows all piece-level info + edit button."""

    edit_requested = pyqtSignal(dict)   # emits the piece dict

    def __init__(self, piece: dict, category: str = "costume", parent=None):
        super().__init__(parent)
        self.setObjectName("piece_row")
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self._piece = piece
        self._category = category
        self._build(piece, category)

    def _build(self, p: dict, category: str):
        lay = QHBoxLayout(self)
        lay.setContentsMargins(16, 10, 16, 10)
        lay.setSpacing(0)

        def _cell(w: QWidget | None = None, stretch: int = 1,
                   text: str = "", align=Qt.AlignmentFlag.AlignVCenter):
            wrapper = QWidget()
            wrapper.setObjectName("piece_cell")
            wl = QHBoxLayout(wrapper)
            wl.setContentsMargins(4, 0, 4, 0)
            wl.setSpacing(0)
            if w:
                wl.addWidget(w, alignment=align)
            elif text:
                lbl = QLabel(text)
                lbl.setObjectName("piece_cell_text")
                wl.addWidget(lbl, alignment=align)
            lay.addWidget(wrapper, stretch)

        # ── Display ID (monospace) ───────────────────────────────
        id_lbl = QLabel(p.get("display_id", p.get("id", "—")))
        id_lbl.setObjectName("piece_display_id")
        _cell(id_lbl, 2)

        # ── Type chip with icon (costume only) ──────────────────
        if category == "costume":
            ptype = p.get("piece_type", "")
            icon_name, icon_color = _TYPE_ICONS.get(ptype, ("fa5s.box", GRAY_600))
            type_w = QWidget()
            type_lay = QHBoxLayout(type_w)
            type_lay.setContentsMargins(0, 0, 0, 0)
            type_lay.setSpacing(5)
            type_lay.setAlignment(Qt.AlignmentFlag.AlignVCenter)

            ico = QLabel()
            ico.setPixmap(qta.icon(icon_name, color=icon_color).pixmap(13, 13))
            type_lbl = QLabel(ptype)
            type_lbl.setObjectName("piece_cell_text")
            type_lay.addWidget(ico)
            type_lay.addWidget(type_lbl)
            _cell(type_w, 2)

        # ── Size ────────────────────────────────────────────────
        _cell(text=str(p.get("size", "—")), stretch=1)

        # ── Quantity (chemise / accessoire) ─────────────────────
        if category in ("chemise", "accessoire"):
            qty = p.get("quantity", "—")
            _cell(text=str(qty), stretch=1)

        # ── Length (pants only, just current value) ─────────────
        if category == "costume":
            length = p.get("length", p.get("current_length"))
            if length is not None:
                _cell(text=f"{length} cm", stretch=2)
            else:
                _cell(text="—", stretch=2)

        # ── Condition ───────────────────────────────────────────
        cond = p.get("condition", "good").lower()
        cond_display = cond.capitalize()
        cfg = _CONDITION_COLORS.get(cond, ("", GRAY_600, "#E2E3E5"))
        _cell(_pill(f"{cfg[0]} {cond_display}", cfg[1], cfg[2]), 2)

        # ── Status ──────────────────────────────────────────────
        status = p.get("status", "available").lower()
        status_display = status.capitalize()
        sc = _STATUS_COLORS.get(status, (GRAY_600, "#E2E3E5"))
        _cell(_pill(status_display, sc[0], sc[1]), 2)

        # ── Edit button ─────────────────────────────────────────
        edit_btn = IconBtn("fa5s.edit", "#F57C00", "Edit piece", sz=30, icon_sz=14)
        edit_btn.clicked.connect(lambda: self.edit_requested.emit(self._piece))
        _cell(edit_btn, 1)


class _PiecesTableHeader(QFrame):
    """Fixed header row for the pieces table."""

    def __init__(self, category: str = "costume", parent=None):
        super().__init__(parent)
        self.setObjectName("pieces_table_header")
        self.setFixedHeight(40)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(16, 0, 16, 0)
        lay.setSpacing(0)

        if category == "costume":
            cols = [
                ("Display ID",  2),
                ("Type",        2),
                ("Size",        1),
                ("Length",      2),
                ("Condition",   2),
                ("Status",      2),
                ("",            1),
            ]
        elif category == "chemise":
            cols = [
                ("Display ID",  2),
                ("Size",        1),
                ("Quantity",    1),
                ("Condition",   2),
                ("Status",      2),
                ("",            1),
            ]
        elif category == "chaussures":
            cols = [
                ("Display ID",  2),
                ("Size",        1),
                ("Condition",   2),
                ("Status",      2),
                ("",            1),
            ]
        else:  # accessoire
            cols = [
                ("Display ID",  2),
                ("Size",        1),
                ("Quantity",    1),
                ("Condition",   2),
                ("Status",      2),
                ("",            1),
            ]

        for label, stretch in cols:
            lbl = QLabel(label)
            lbl.setObjectName("pieces_header_cell")
            lay.addWidget(lbl, stretch)


# ─────────────────────────────────────────────
#  TABS
# ─────────────────────────────────────────────

class _OverviewTab(QScrollArea):
    """Overview tab: availability stats + item info."""

    def __init__(self, data: dict, cfg: dict, pieces: list[dict],
                 category: str = "costume", parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setObjectName("detail_tab_scroll")

        body = QWidget()
        body.setObjectName("detail_tab_body")
        lay = QVBoxLayout(body)
        lay.setContentsMargins(28, 24, 28, 24)
        lay.setSpacing(6)

        # ── Availability ──────────────────────────────────────
        lay.addWidget(_section_title("Availability"))
        lay.addSpacing(8)

        avail  = data.get("available", 0)
        total  = data.get("total", 0)
        rented = total - avail

        n_clean  = sum(1 for p in pieces
                       if p.get("status", "").lower() == "cleaning")
        n_damage = sum(1 for p in pieces
                       if p.get("condition", "").lower() == "damaged")

        chips_row = QWidget()
        cr = QHBoxLayout(chips_row)
        cr.setContentsMargins(0, 0, 0, 0)
        cr.setSpacing(12)

        for num, lbl, color in [
            (str(avail),   "Available", SUCCESS),
            (str(rented),  "Rented",    DANGER),
            (str(n_clean), "Cleaning",  PURPLE),
            (str(n_damage),"Damaged",   GRAY_600),
            (str(total),   "Total",     PRIMARY),
        ]:
            cr.addWidget(_stat_chip(num, lbl, color), 1)

        lay.addWidget(chips_row)
        lay.addSpacing(8)
        lay.addWidget(_AvailabilityBar(avail, total))

        # ── Details ───────────────────────────────────────────
        lay.addSpacing(20)
        lay.addWidget(_divider())
        lay.addSpacing(16)

        section_label = {
            "costume":    "Series Information",
            "chemise":    "Chemise Information",
            "chaussures": "Shoe Information",
            "accessoire": "Accessoire Information",
        }.get(category, "Details")
        lay.addWidget(_section_title(section_label))
        lay.addSpacing(6)

        lay.addWidget(_info_row("ID", data.get("id", "—"), "fa5s.hashtag"))
        if "name" in data:
            lay.addWidget(_info_row("Name",  data["name"],  "fa5s.tag"))
        if "type" in data:
            lay.addWidget(_info_row("Type",  data["type"],  "fa5s.layer-group"))
        if "color" in data:
            lay.addWidget(_info_row("Color", data["color"], "fa5s.palette"))
        if "sizes" in data:
            lay.addWidget(_info_row("Sizes", data["sizes"], "fa5s.ruler-combined"))

        # ── Piece type breakdown (costume only) ─────────────
        if pieces and category == "costume":
            lay.addSpacing(20)
            lay.addWidget(_divider())
            lay.addSpacing(16)
            lay.addWidget(_section_title("Piece Breakdown"))
            lay.addSpacing(10)

            by_type: dict[str, int] = {}
            for p in pieces:
                pt = p.get("piece_type", "Unknown")
                by_type[pt] = by_type.get(pt, 0) + 1

            grid_w = QWidget()
            grid = QGridLayout(grid_w)
            grid.setContentsMargins(0, 0, 0, 0)
            grid.setSpacing(10)

            for col, (ptype, count) in enumerate(by_type.items()):
                icon_name, icon_color = _TYPE_ICONS.get(
                    ptype, ("fa5s.box", GRAY_600))
                chip = QFrame()
                chip.setObjectName("piece_type_chip")
                cl = QVBoxLayout(chip)
                cl.setContentsMargins(16, 14, 16, 14)
                cl.setSpacing(4)
                cl.setAlignment(Qt.AlignmentFlag.AlignCenter)

                ico = QLabel()
                ico.setPixmap(
                    qta.icon(icon_name, color=icon_color).pixmap(20, 20))
                ico.setAlignment(Qt.AlignmentFlag.AlignCenter)
                cl.addWidget(ico)

                num_lbl = QLabel(str(count))
                num_lbl.setObjectName("piece_type_num")
                num_lbl.setStyleSheet(f"color: {icon_color};")
                num_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                cl.addWidget(num_lbl)

                type_lbl = QLabel(ptype + "s")
                type_lbl.setObjectName("piece_type_label")
                type_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                cl.addWidget(type_lbl)

                grid.addWidget(chip, 0, col)

            lay.addWidget(grid_w)

        # ── Size breakdown (non-costume) ─────────────────────
        if pieces and category != "costume":
            lay.addSpacing(20)
            lay.addWidget(_divider())
            lay.addSpacing(16)
            lay.addWidget(_section_title("Size Breakdown"))
            lay.addSpacing(10)

            grid_w = QWidget()
            grid = QGridLayout(grid_w)
            grid.setContentsMargins(0, 0, 0, 0)
            grid.setSpacing(10)

            for col, p in enumerate(pieces):
                chip = QFrame()
                chip.setObjectName("piece_type_chip")
                cl = QVBoxLayout(chip)
                cl.setContentsMargins(16, 14, 16, 14)
                cl.setSpacing(4)
                cl.setAlignment(Qt.AlignmentFlag.AlignCenter)

                size_lbl = QLabel(str(p.get("size", "—")))
                size_lbl.setObjectName("piece_type_num")
                size_lbl.setStyleSheet(f"color: {ACCENT};")
                size_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                cl.addWidget(size_lbl)

                status = p.get("status", "available").lower()
                status_display = status.capitalize()
                sc = _STATUS_COLORS.get(status, (GRAY_600, "#E2E3E5"))
                cl.addWidget(_pill(status_display, sc[0], sc[1]))

                grid.addWidget(chip, col // 4, col % 4)

            lay.addWidget(grid_w)

        lay.addStretch()
        self.setWidget(body)


class _PiecesTab(QWidget):
    """Pieces tab: filterable table of every individual piece."""

    def __init__(self, pieces: list[dict], category: str = "costume",
                 parent=None):
        super().__init__(parent)
        self._all_pieces = pieces
        self._category = category
        self._filter_type = "All"
        self._filter_size = "All"
        self._filter_status = "All"
        self._search_text = ""
        self._build_ui()
        self._refresh()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Filter bar ────────────────────────────────────────
        filter_bar = QFrame()
        filter_bar.setObjectName("pieces_filter_bar")
        filter_bar.setFixedHeight(56)
        fb_lay = QHBoxLayout(filter_bar)
        fb_lay.setContentsMargins(16, 0, 16, 0)
        fb_lay.setSpacing(10)

        # Search
        self._search = QLineEdit()
        self._search.setObjectName("pieces_search")
        self._search.setPlaceholderText("Search by ID, type, size…")
        self._search.setFixedHeight(34)
        self._search.setMaximumWidth(220)
        self._search.textChanged.connect(self._on_search)

        search_icon = QLabel()
        search_icon.setPixmap(
            qta.icon("fa5s.search", color=GRAY_600).pixmap(13, 13))
        fb_lay.addWidget(search_icon)
        fb_lay.addWidget(self._search)
        fb_lay.addSpacing(10)

        # Type filter (costume only)
        if self._category == "costume":
            type_lbl = QLabel("Type:")
            type_lbl.setObjectName("pieces_filter_label")
            fb_lay.addWidget(type_lbl)

            self._type_combo = QComboBox()
            self._type_combo.setObjectName("pieces_filter_combo")
            self._type_combo.setFixedHeight(34)
            self._type_combo.addItems(["All", "Vest", "Pants", "Jacket"])
            self._type_combo.currentTextChanged.connect(self._on_filter_type)
            fb_lay.addWidget(self._type_combo)
            fb_lay.addSpacing(10)

        # Size filter
        sizes = sorted({str(p.get("size", "")) for p in self._all_pieces})
        size_lbl = QLabel("Size:")
        size_lbl.setObjectName("pieces_filter_label")
        fb_lay.addWidget(size_lbl)

        self._size_combo = QComboBox()
        self._size_combo.setObjectName("pieces_filter_combo")
        self._size_combo.setFixedHeight(34)
        self._size_combo.addItems(["All"] + [s for s in sizes if s])
        self._size_combo.currentTextChanged.connect(self._on_filter_size)
        fb_lay.addWidget(self._size_combo)
        fb_lay.addSpacing(10)

        # Status filter
        status_lbl = QLabel("Status:")
        status_lbl.setObjectName("pieces_filter_label")
        fb_lay.addWidget(status_lbl)

        self._status_combo = QComboBox()
        self._status_combo.setObjectName("pieces_filter_combo")
        self._status_combo.setFixedHeight(34)
        statuses = sorted({p.get("status", "available").capitalize()
                          for p in self._all_pieces})
        self._status_combo.addItems(["All"] + statuses)
        self._status_combo.currentTextChanged.connect(self._on_filter_status)
        fb_lay.addWidget(self._status_combo)

        fb_lay.addStretch()

        # Count label
        self._count_lbl = QLabel("")
        self._count_lbl.setObjectName("pieces_count_label")
        fb_lay.addWidget(self._count_lbl)

        root.addWidget(filter_bar)

        # ── Table header ─────────────────────────────────────
        root.addWidget(_PiecesTableHeader(self._category))

        # ── Scrollable rows ───────────────────────────────────
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setObjectName("pieces_scroll")

        self._rows_container = QWidget()
        self._rows_container.setObjectName("pieces_rows_container")
        self._rows_layout = QVBoxLayout(self._rows_container)
        self._rows_layout.setContentsMargins(0, 0, 0, 0)
        self._rows_layout.setSpacing(0)
        self._rows_layout.addStretch()

        scroll.setWidget(self._rows_container)
        root.addWidget(scroll, 1)

    def _on_search(self, text: str):
        self._search_text = text.lower().strip()
        self._refresh()

    def _on_filter_type(self, val: str):
        self._filter_type = val
        self._refresh()

    def _on_filter_size(self, val: str):
        self._filter_size = val
        self._refresh()

    def _on_filter_status(self, val: str):
        self._filter_status = val
        self._refresh()

    def _filtered(self) -> list[dict]:
        out = []
        for p in self._all_pieces:
            if (self._category == "costume" and
                    self._filter_type != "All" and
                    p.get("piece_type") != self._filter_type):
                continue
            if (self._filter_size != "All" and
                    str(p.get("size", "")) != self._filter_size):
                continue
            if (self._filter_status != "All" and
                    p.get("status", "available").capitalize() !=
                    self._filter_status):
                continue
            if self._search_text:
                haystack = (
                    p.get("display_id", "").lower() +
                    p.get("piece_type", "").lower() +
                    str(p.get("size", "")) +
                    p.get("condition", "").lower() +
                    p.get("status", "").lower()
                )
                if self._search_text not in haystack:
                    continue
            out.append(p)
        return out

    def _refresh(self):
        lay = self._rows_layout
        # Remove all except the trailing stretch
        while lay.count() > 1:
            item = lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        pieces = self._filtered()
        self._count_lbl.setText(f"{len(pieces)} pieces")

        if not pieces:
            empty = QLabel("No pieces match your filter")
            empty.setObjectName("pieces_empty")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lay.insertWidget(0, empty)
            return

        for i, piece in enumerate(pieces):
            row = _PieceRow(piece, self._category)
            row.edit_requested.connect(self._on_edit_piece)
            lay.insertWidget(i, row)

    def _on_edit_piece(self, piece: dict):
        """Open the piece edit dialog and save changes back."""
        dlg = _PieceEditDialog(piece, self._category, parent=self)
        dlg.saved.connect(lambda updates: self._apply_piece_edit(piece, updates))
        dlg.exec()

    def _apply_piece_edit(self, piece: dict, updates: dict):
        """Update the piece dict in-place and refresh the table."""
        piece["condition"] = updates["condition"]
        if "length" in updates:
            piece["length"] = updates["length"]
        if "quantity" in updates:
            piece["quantity"] = updates["quantity"]
        self._refresh()


# ─────────────────────────────────────────────
#  MAIN DIALOG
# ─────────────────────────────────────────────

class InventoryDetailsDialog(QDialog):
    """
    Detail dialog for any inventory item.

    Args:
        item_data : dict with item fields (including 'pieces' list)
        category  : "costume" | "chemise" | "chaussures" | "accessoire"
        parent    : parent widget
    """

    def __init__(self, item_data: dict, category: str, parent=None):
        super().__init__(parent)
        self._data     = item_data
        self._category = category.lower()
        self._cfg      = _CAT_CFG.get(self._category, _CAT_CFG["costume"])

        # Get real pieces from the data
        self._pieces: list[dict] = item_data.get("pieces", [])

        self.setWindowTitle(f"Details — {self._display_name()}")
        self.setWindowFlags(
            Qt.WindowType.Dialog |
            Qt.WindowType.WindowTitleHint |
            Qt.WindowType.WindowCloseButtonHint
        )
        self.setModal(True)
        self.setObjectName("InventoryDetailsDialog")

        # Size — wider for costume, narrower for others
        if self._pieces:
            self.resize(860, 640)
            self.setMinimumSize(720, 480)
        else:
            self.setFixedWidth(520)
            self.setMinimumHeight(420)

        self._build_ui()

    def _display_name(self) -> str:
        return (self._data.get("name") or
                f"{self._data.get('type', '')} ({self._data.get('color', '')})")

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Gradient header ───────────────────────────────────────
        header = QFrame()
        header.setObjectName("detail_header")
        header.setFixedHeight(80)
        header.setStyleSheet(f"""
            QFrame#detail_header {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {self._cfg['color']}, stop:1 {self._cfg['grad']});
                border-top-left-radius: 0px;
                border-top-right-radius: 0px;
            }}
        """)
        h_lay = QHBoxLayout(header)
        h_lay.setContentsMargins(24, 0, 24, 0)
        h_lay.setSpacing(14)

        # Icon circle
        icon_circle = QLabel()
        icon_circle.setObjectName("detail_header_icon")
        icon_circle.setFixedSize(46, 46)
        icon_circle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_circle.setPixmap(
            qta.icon(self._cfg["icon"], color="white").pixmap(22, 22))
        h_lay.addWidget(icon_circle)

        # Title area
        title_lay = QVBoxLayout()
        title_lay.setSpacing(2)

        title = QLabel(self._display_name())
        title.setObjectName("detail_header_title")
        title_lay.addWidget(title)

        sub_parts = []
        if self._category == "costume":
            sub_parts = [
                self._data.get("type", ""),
                self._data.get("color", ""),
                f"{len(self._pieces)} pieces",
            ]
        elif self._category == "chemise":
            sub_parts = [
                self._data.get("color", ""),
                f"{self._data.get('total', 0)} total",
            ]
        elif self._category == "chaussures":
            sub_parts = [
                self._data.get("color", ""),
                self._data.get("sizes", ""),
            ]
        elif self._category == "accessoire":
            sub_parts = [
                self._data.get("color", ""),
                f"{self._data.get('total', 0)} total",
            ]

        sub = QLabel("  ·  ".join(p for p in sub_parts if p))
        sub.setObjectName("detail_header_sub")
        title_lay.addWidget(sub)
        h_lay.addLayout(title_lay, 1)

        # ID badge
        id_lbl = QLabel(self._data.get("id", ""))
        id_lbl.setObjectName("detail_id_badge")
        id_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        id_lbl.setFixedHeight(30)
        h_lay.addWidget(id_lbl)

        root.addWidget(header)

        # ── Tab widget or simple view ─────────────────────────────
        if self._pieces:
            self._tabs = QTabWidget()
            self._tabs.setObjectName("detail_tabs")
            self._tabs.setDocumentMode(True)

            self._tabs.addTab(
                _OverviewTab(self._data, self._cfg, self._pieces,
                             self._category),
                qta.icon("fa5s.chart-pie", color=PRIMARY), "Overview")
            self._tabs.addTab(
                _PiecesTab(self._pieces, self._category),
                qta.icon("fa5s.th-list", color=PRIMARY),
                f"Pieces ({len(self._pieces)})")

            root.addWidget(self._tabs, 1)
        else:
            overview = _OverviewTab(self._data, self._cfg, [],
                                    self._category)
            root.addWidget(overview, 1)

        # ── Footer ────────────────────────────────────────────────
        footer = QFrame()
        footer.setObjectName("detail_footer")
        footer.setFixedHeight(56)
        f_lay = QHBoxLayout(footer)
        f_lay.setContentsMargins(20, 0, 20, 0)
        f_lay.setSpacing(10)
        f_lay.addStretch()

        close_btn = Btn("Close", "fa5s.times", "secondary", size=38)
        close_btn.clicked.connect(self.reject)
        f_lay.addWidget(close_btn)
        root.addWidget(footer)