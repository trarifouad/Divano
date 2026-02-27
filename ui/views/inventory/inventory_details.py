"""
inventory_details.py
--------------------
Simple, practical inventory detail dialog.
Styled entirely via style.qss object names — no inline styles.

Layout:
    ┌─ Header ──────────────────────────────────────────────┐
    │  Name · meta             [Total] [Avail] [Rented] …   │
    ├─ Filter bar ──────────────────────────────────────────┤
    │  [Search] [Type▼] [Size▼] [Status▼]        N of M    │
    ├─ Table header (dark navy) ────────────────────────────┤
    │  ID | TYPE | SIZE | LENGTH | CONDITION | STATUS |     │
    ├─ Scrollable rows ─────────────────────────────────────┤
    │  …                                                    │
    ├─ Footer ──────────────────────────────────────────────┤
    │                                             [Close]   │
    └───────────────────────────────────────────────────────┘
"""

from __future__ import annotations

import qtawesome as qta
from PyQt6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QScrollArea, QComboBox, QLineEdit, QSpinBox,
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from ui.widgets.action_buttons import Btn, IconBtn


# ─────────────────────────────────────────────
#  Semantic pill colors (not in QSS → kept here)
# ─────────────────────────────────────────────

_STATUS_PILL = {
    "available": ("#16A34A", "#DCFCE7"),
    "reserved":  ("#D97706", "#FEF3C7"),
    "rented":    ("#DC2626", "#FEE2E2"),
    "cleaning":  ("#7C3AED", "#EDE9FE"),
    "damaged":   ("#6B7280", "#F3F4F6"),
}
_COND_PILL = {
    "new":     ("#16A34A", "#DCFCE7"),
    "good":    ("#16A34A", "#DCFCE7"),
    "fair":    ("#D97706", "#FEF3C7"),
    "damaged": ("#DC2626", "#FEE2E2"),
    "lost":    ("#6B7280", "#F3F4F6"),
}

# Stat chip accent colors (QSS sets font/bg; color is semantic)
_STAT_COLORS = {
    "Total":     "#1C2C55",
    "Available": "#16A34A",
    "Rented":    "#DC2626",
    "Cleaning":  "#7C3AED",
    "Damaged":   "#6B7280",
}

_TYPE_ICON = {
    "Vest":   ("fa5s.tshirt",     "#1C2C55"),
    "Pants":  ("fa5s.grip-lines", "#16A34A"),
    "Jacket": ("fa5s.user-tie",   "#7C3AED"),
}


# ─────────────────────────────────────────────
#  Tiny helpers
# ─────────────────────────────────────────────

def _pill(text: str, fg: str, bg: str) -> QLabel:
    """Coloured status / condition pill."""
    lbl = QLabel(text)
    lbl.setFixedHeight(20)
    lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
    lbl.setStyleSheet(
        f"color:{fg}; background:{bg}; border-radius:10px;"
        f" padding:0 9px; font-size:10px; font-weight:600;"
    )
    return lbl


def _hsep() -> QFrame:
    f = QFrame()
    f.setFrameShape(QFrame.Shape.HLine)
    f.setObjectName("detail_divider")
    f.setFixedHeight(1)
    return f


# ─────────────────────────────────────────────
#  HEADER
# ─────────────────────────────────────────────

class _Header(QFrame):
    """
    White bar: name + meta on the left, stat chips on the right.
    Uses #view_title, #filter_label, #detail_stat_chip, #detail_stat_num,
    #detail_stat_label from style.qss.
    """

    def __init__(self, data: dict, pieces: list[dict],
                 category: str, parent=None):
        super().__init__(parent)
        self.setFixedHeight(68)
        self.setStyleSheet(
            "background:#FFFFFF; border-bottom:1px solid #E5E7EB;")

        lay = QHBoxLayout(self)
        lay.setContentsMargins(24, 0, 20, 0)
        lay.setSpacing(14)

        # ── Name ──────────────────────────────────────────────
        name = (data.get("name") or
                f"{data.get('type', '')} {data.get('color', '')}").strip()
        name_lbl = QLabel(name)
        name_lbl.setObjectName("view_title")
        lay.addWidget(name_lbl)

        # ── Meta ──────────────────────────────────────────────
        parts = []
        if category == "costume" and data.get("type"):
            parts.append(data["type"])
        if data.get("color"):
            parts.append(data["color"])
        if data.get("sizes"):
            parts.append(f"Sizes {data['sizes']}")
        if parts:
            meta = QLabel("  ·  ".join(parts))
            meta.setObjectName("filter_label")
            lay.addWidget(meta)

        lay.addStretch()

        # ── Stat chips ────────────────────────────────────────
        total    = len(pieces)
        avail    = sum(1 for p in pieces
                       if p.get("status", "available").lower() == "available")
        rented   = sum(1 for p in pieces
                       if p.get("status", "").lower() == "rented")
        cleaning = sum(1 for p in pieces
                       if p.get("status", "").lower() == "cleaning")
        damaged  = sum(1 for p in pieces
                       if p.get("condition", "").lower() == "damaged")

        for label, val in [
            ("Total",     total),
            ("Available", avail),
            ("Rented",    rented),
            ("Cleaning",  cleaning),
            ("Damaged",   damaged),
        ]:
            chip = QFrame()
            chip.setObjectName("detail_stat_chip")
            chip_lay = QVBoxLayout(chip)
            chip_lay.setContentsMargins(12, 6, 12, 6)
            chip_lay.setSpacing(1)
            chip_lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

            num = QLabel(str(val))
            num.setObjectName("detail_stat_num")
            num.setStyleSheet(
                f"color:{_STAT_COLORS[label]}; background:transparent;")
            num.setAlignment(Qt.AlignmentFlag.AlignCenter)
            chip_lay.addWidget(num)

            lbl = QLabel(label)
            lbl.setObjectName("detail_stat_label")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            chip_lay.addWidget(lbl)

            lay.addWidget(chip)


# ─────────────────────────────────────────────
#  FILTER BAR
# ─────────────────────────────────────────────

class _FilterBar(QFrame):
    """
    Search + dropdowns.
    Uses #pieces_filter_bar, #pieces_search, #pieces_filter_combo,
    #pieces_filter_label, #pieces_count_label from style.qss.
    """
    changed = pyqtSignal()

    def __init__(self, pieces: list[dict], category: str, parent=None):
        super().__init__(parent)
        self._category = category
        self.setObjectName("pieces_filter_bar")
        self.setFixedHeight(52)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(16, 0, 16, 0)
        lay.setSpacing(8)

        # Search
        self._search = QLineEdit()
        self._search.setObjectName("pieces_search")
        self._search.setPlaceholderText("Search by ID, size…")
        self._search.setFixedWidth(200)
        self._search.setFixedHeight(34)
        self._search.setClearButtonEnabled(True)
        self._search.textChanged.connect(self.changed)
        lay.addWidget(self._search)

        # Type (costume only)
        self._type_cb = None
        if category == "costume":
            lbl = QLabel("Type")
            lbl.setObjectName("pieces_filter_label")
            lay.addWidget(lbl)

            self._type_cb = QComboBox()
            self._type_cb.setObjectName("pieces_filter_combo")
            self._type_cb.setFixedHeight(34)
            self._type_cb.addItems(["All", "Vest", "Pants", "Jacket"])
            self._type_cb.currentIndexChanged.connect(self.changed)
            lay.addWidget(self._type_cb)

        # Size
        sizes = sorted(
            {str(p.get("size", "")) for p in pieces if p.get("size")},
            key=lambda x: int(x) if x.isdigit() else 0)

        lbl2 = QLabel("Size")
        lbl2.setObjectName("pieces_filter_label")
        lay.addWidget(lbl2)

        self._size_cb = QComboBox()
        self._size_cb.setObjectName("pieces_filter_combo")
        self._size_cb.setFixedHeight(34)
        self._size_cb.addItems(["All"] + sizes)
        self._size_cb.currentIndexChanged.connect(self.changed)
        lay.addWidget(self._size_cb)

        # Status
        statuses = sorted({p.get("status", "available").capitalize()
                           for p in pieces})

        lbl3 = QLabel("Status")
        lbl3.setObjectName("pieces_filter_label")
        lay.addWidget(lbl3)

        self._status_cb = QComboBox()
        self._status_cb.setObjectName("pieces_filter_combo")
        self._status_cb.setFixedHeight(34)
        self._status_cb.addItems(["All"] + statuses)
        self._status_cb.currentIndexChanged.connect(self.changed)
        lay.addWidget(self._status_cb)

        lay.addStretch()

        self.count_lbl = QLabel("")
        self.count_lbl.setObjectName("pieces_count_label")
        lay.addWidget(self.count_lbl)

    def filters(self) -> dict:
        return {
            "search": self._search.text().lower().strip(),
            "type":   self._type_cb.currentText() if self._type_cb else "All",
            "size":   self._size_cb.currentText(),
            "status": self._status_cb.currentText(),
        }


# ─────────────────────────────────────────────
#  TABLE HEADER  (dark navy, matches DataTable)
# ─────────────────────────────────────────────

class _TableHeader(QFrame):
    """
    Column header row.
    Uses #pieces_table_header, #pieces_header_cell from style.qss.
    """

    def __init__(self, category: str, parent=None):
        super().__init__(parent)
        self.setObjectName("pieces_table_header")
        self.setFixedHeight(40)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(20, 0, 16, 0)
        lay.setSpacing(0)

        def _col(text: str, stretch: int):
            lbl = QLabel(text)
            lbl.setObjectName("pieces_header_cell")
            lay.addWidget(lbl, stretch)

        _col("ID",        3)
        if category == "costume":
            _col("TYPE",  2)
        _col("SIZE",      1)
        if category == "costume":
            _col("LENGTH",2)
        if category in ("chemise", "accessoire"):
            _col("QTY",   1)
        _col("CONDITION", 2)
        _col("STATUS",    2)
        _col("",          1)   # edit button column


# ─────────────────────────────────────────────
#  PIECE ROW
# ─────────────────────────────────────────────

class _PieceRow(QFrame):
    """
    One data row.
    Uses #piece_row, #piece_cell, #piece_display_id, #piece_cell_text
    from style.qss.
    """
    edit_requested = pyqtSignal(dict)

    def __init__(self, piece: dict, category: str, parent=None):
        super().__init__(parent)
        self.setObjectName("piece_row")
        self.setFixedHeight(46)
        self._piece = piece
        self._build(piece, category)

    def _build(self, p: dict, category: str):
        lay = QHBoxLayout(self)
        lay.setContentsMargins(20, 0, 12, 0)
        lay.setSpacing(0)

        def _wrap(widget: QWidget, stretch: int):
            """Put widget inside a transparent cell wrapper."""
            cell = QWidget()
            cell.setObjectName("piece_cell")
            cl = QHBoxLayout(cell)
            cl.setContentsMargins(0, 0, 8, 0)
            cl.setSpacing(0)
            cl.addWidget(widget)
            cl.addStretch()
            lay.addWidget(cell, stretch)

        def _text(text: str) -> QLabel:
            lbl = QLabel(str(text) if text else "—")
            lbl.setObjectName("piece_cell_text")
            return lbl

        # ── ID ──────────────────────────────────────────────────
        id_lbl = QLabel(p.get("display_id", p.get("id", "—")))
        id_lbl.setObjectName("piece_display_id")
        _wrap(id_lbl, 3)

        # ── Type + icon (costume) ────────────────────────────────
        if category == "costume":
            ptype = p.get("piece_type", "")
            icon_name, icon_color = _TYPE_ICON.get(
                ptype, ("fa5s.box", "#6C757D"))

            type_w = QWidget()
            type_w.setObjectName("piece_cell")
            tl = QHBoxLayout(type_w)
            tl.setContentsMargins(0, 0, 0, 0)
            tl.setSpacing(6)

            ico = QLabel()
            ico.setPixmap(qta.icon(icon_name, color=icon_color).pixmap(13, 13))
            tl.addWidget(ico)

            type_lbl = QLabel(ptype)
            type_lbl.setObjectName("piece_cell_text")
            tl.addWidget(type_lbl)
            tl.addStretch()
            lay.addWidget(type_w, 2)

        # ── Size ─────────────────────────────────────────────────
        _wrap(_text(p.get("size", "")), 1)

        # ── Length (costume) ─────────────────────────────────────
        if category == "costume":
            length = p.get("length", p.get("current_length"))
            _wrap(_text(f"{length} cm" if length else ""), 2)

        # ── Quantity (chemise / accessoire) ──────────────────────
        if category in ("chemise", "accessoire"):
            _wrap(_text(p.get("quantity", "")), 1)

        # ── Condition pill ───────────────────────────────────────
        cond = p.get("condition", "good").lower()
        fg, bg = _COND_PILL.get(cond, ("#6B7280", "#F3F4F6"))
        cond_cell = QWidget()
        cond_cell.setObjectName("piece_cell")
        cc = QHBoxLayout(cond_cell)
        cc.setContentsMargins(0, 0, 0, 0)
        cc.addWidget(_pill(cond.capitalize(), fg, bg))
        cc.addStretch()
        lay.addWidget(cond_cell, 2)

        # ── Status pill ──────────────────────────────────────────
        status = p.get("status", "available").lower()
        fg2, bg2 = _STATUS_PILL.get(status, ("#6B7280", "#F3F4F6"))
        stat_cell = QWidget()
        stat_cell.setObjectName("piece_cell")
        sc = QHBoxLayout(stat_cell)
        sc.setContentsMargins(0, 0, 0, 0)
        sc.addWidget(_pill(status.capitalize(), fg2, bg2))
        sc.addStretch()
        lay.addWidget(stat_cell, 2)

        # ── Edit button ──────────────────────────────────────────
        edit_btn = IconBtn("fa5s.edit", "#6C757D", "Edit", sz=28, icon_sz=12)
        edit_btn.clicked.connect(lambda: self.edit_requested.emit(self._piece))
        btn_cell = QWidget()
        btn_cell.setObjectName("piece_cell")
        bc = QHBoxLayout(btn_cell)
        bc.setContentsMargins(0, 0, 0, 0)
        bc.addStretch()
        bc.addWidget(edit_btn)
        lay.addWidget(btn_cell, 1)


# ─────────────────────────────────────────────
#  PIECE LIST  (filter bar + header + scroll)
# ─────────────────────────────────────────────

class _PieceList(QWidget):
    def __init__(self, pieces: list[dict], category: str, parent=None):
        super().__init__(parent)
        self._all      = pieces
        self._category = category

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self._filter_bar = _FilterBar(pieces, category)
        self._filter_bar.changed.connect(self._refresh)
        root.addWidget(self._filter_bar)

        root.addWidget(_TableHeader(category))

        scroll = QScrollArea()
        scroll.setObjectName("pieces_scroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        self._container = QWidget()
        self._container.setObjectName("pieces_rows_container")
        self._vlay = QVBoxLayout(self._container)
        self._vlay.setContentsMargins(0, 0, 0, 0)
        self._vlay.setSpacing(0)
        self._vlay.addStretch()

        scroll.setWidget(self._container)
        root.addWidget(scroll, 1)

        self._refresh()

    def _filtered(self) -> list[dict]:
        f = self._filter_bar.filters()
        out = []
        for p in self._all:
            if (self._category == "costume" and
                    f["type"] != "All" and
                    p.get("piece_type") != f["type"]):
                continue
            if (f["size"] != "All" and
                    str(p.get("size", "")) != f["size"]):
                continue
            if (f["status"] != "All" and
                    p.get("status", "available").capitalize() != f["status"]):
                continue
            if f["search"]:
                hay = (p.get("display_id", "").lower() +
                       p.get("piece_type", "").lower() +
                       str(p.get("size", "")) +
                       p.get("condition", "").lower() +
                       p.get("status", "").lower())
                if f["search"] not in hay:
                    continue
            out.append(p)
        return out

    def _refresh(self):
        lay = self._vlay
        # Remove all rows (keep the trailing stretch)
        while lay.count() > 1:
            item = lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        pieces = self._filtered()
        self._filter_bar.count_lbl.setText(
            f"{len(pieces)} of {len(self._all)} pieces")

        if not pieces:
            empty = QLabel("No pieces match your filters.")
            empty.setObjectName("pieces_empty")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lay.insertWidget(0, empty)
            return

        for i, piece in enumerate(pieces):
            row = _PieceRow(piece, self._category)
            row.edit_requested.connect(self._on_edit)
            lay.insertWidget(i, row)

    def _on_edit(self, piece: dict):
        dlg = _PieceEditDialog(piece, self._category, parent=self)
        dlg.saved.connect(lambda u: self._apply(piece, u))
        dlg.exec()

    def _apply(self, piece: dict, updates: dict):
        piece.update(updates)
        self._refresh()


# ─────────────────────────────────────────────
#  EDIT DIALOG
# ─────────────────────────────────────────────

class _PieceEditDialog(QDialog):
    """
    Minimal edit form — reuses _BaseFormDialog QSS rules for inputs,
    and #detail_footer for the button strip.
    """
    saved = pyqtSignal(dict)

    def __init__(self, piece: dict, category: str = "costume", parent=None):
        super().__init__(parent)
        self._piece    = piece
        self._category = category
        self.setWindowTitle(f"Edit — {piece.get('display_id', 'Piece')}")
        self.setWindowFlags(
            Qt.WindowType.Dialog |
            Qt.WindowType.WindowTitleHint |
            Qt.WindowType.WindowCloseButtonHint)
        self.setModal(True)
        self.setFixedWidth(340)
        # Dialog background matches app
        self.setStyleSheet("QDialog { background: #FFFFFF; }")
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Title strip ───────────────────────────────────────
        strip = QFrame()
        strip.setFixedHeight(52)
        strip.setStyleSheet(
            "background:#f8f9fa; border-bottom:1px solid #dee2e6;")
        sl = QHBoxLayout(strip)
        sl.setContentsMargins(20, 0, 20, 0)
        sl.setSpacing(10)

        ic = QLabel()
        ic.setPixmap(qta.icon("fa5s.edit", color="#1C2C55").pixmap(15, 15))

        title = QLabel(self._piece.get("display_id", "Piece"))
        title.setObjectName("section_title")

        size_lbl = QLabel(f"Size {self._piece.get('size', '—')}")
        size_lbl.setObjectName("filter_label")

        sl.addWidget(ic)
        sl.addWidget(title)
        sl.addWidget(size_lbl)
        sl.addStretch()
        root.addWidget(strip)

        # ── Form body ─────────────────────────────────────────
        body = QWidget()
        body.setStyleSheet("background:#FFFFFF;")
        bl = QVBoxLayout(body)
        bl.setContentsMargins(20, 18, 20, 16)
        bl.setSpacing(12)

        def _field(label_text: str, widget: QWidget):
            lbl = QLabel(label_text)
            lbl.setObjectName("settings_field_label")
            bl.addWidget(lbl)
            bl.addWidget(widget)

        # Input style reused from _BaseFormDialog in QSS
        input_style = (
            "background:#f8f9fa; border:1px solid #dee2e6;"
            " border-radius:6px; padding:0 10px; height:36px;"
            " font-size:13px; color:#212529;"
        )

        # Length (pants only)
        if self._category == "costume" and \
                self._piece.get("piece_type") == "Pants":
            self._length_spin = QSpinBox()
            self._length_spin.setRange(60, 150)
            self._length_spin.setSuffix(" cm")
            self._length_spin.setFixedHeight(36)
            self._length_spin.setStyleSheet(input_style)
            cur = self._piece.get("length",
                                  self._piece.get("current_length", 100))
            self._length_spin.setValue(cur or 100)
            _field("Length", self._length_spin)

        # Quantity (non-costume)
        if self._category in ("chemise", "accessoire"):
            self._qty_spin = QSpinBox()
            self._qty_spin.setRange(0, 999)
            self._qty_spin.setSuffix(" pcs")
            self._qty_spin.setFixedHeight(36)
            self._qty_spin.setStyleSheet(input_style)
            self._qty_spin.setValue(self._piece.get("quantity", 1))
            _field("Quantity", self._qty_spin)

        # Condition
        self._cond_combo = QComboBox()
        self._cond_combo.setFixedHeight(36)
        self._cond_combo.setStyleSheet(input_style)
        conditions = ["new", "good", "fair", "damaged"]
        self._cond_combo.addItems([c.capitalize() for c in conditions])
        cur_cond = self._piece.get("condition", "good").lower()
        idx = conditions.index(cur_cond) if cur_cond in conditions else 1
        self._cond_combo.setCurrentIndex(idx)
        _field("Condition", self._cond_combo)

        bl.addStretch()
        root.addWidget(body, 1)

        # ── Footer ────────────────────────────────────────────
        footer = QFrame()
        footer.setObjectName("detail_footer")
        footer.setFixedHeight(54)
        fl = QHBoxLayout(footer)
        fl.setContentsMargins(16, 0, 16, 0)
        fl.setSpacing(8)
        fl.addStretch()

        cancel = Btn("Cancel", "fa5s.times", "secondary", size=36)
        cancel.clicked.connect(self.reject)
        fl.addWidget(cancel)

        save = Btn("Save", "fa5s.check", "primary", size=36)
        save.clicked.connect(self._on_save)
        fl.addWidget(save)

        root.addWidget(footer)

    def _on_save(self):
        out = {"condition": self._cond_combo.currentText().lower()}
        if hasattr(self, "_length_spin"):
            out["length"] = self._length_spin.value()
        if hasattr(self, "_qty_spin"):
            out["quantity"] = self._qty_spin.value()
        self.saved.emit(out)
        self.accept()


# ─────────────────────────────────────────────
#  MAIN DIALOG
# ─────────────────────────────────────────────

class InventoryDetailsDialog(QDialog):
    """
    Inventory detail dialog styled to match the existing app QSS.

    Args:
        item_data : dict with item fields + "pieces" list
        category  : "costume" | "chemise" | "chaussures" | "accessoire"
        parent    : parent widget
    """

    def __init__(self, item_data: dict, category: str, parent=None):
        super().__init__(parent)
        self._data     = item_data
        self._category = category.lower()
        self._pieces   = item_data.get("pieces", [])

        name = (item_data.get("name") or
                f"{item_data.get('type', '')} "
                f"{item_data.get('color', '')}").strip()

        self.setWindowTitle(name)
        self.setWindowFlags(
            Qt.WindowType.Dialog |
            Qt.WindowType.WindowTitleHint |
            Qt.WindowType.WindowCloseButtonHint)
        self.setModal(True)
        self.resize(840, 580)
        self.setMinimumSize(660, 420)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Header
        root.addWidget(
            _Header(item_data, self._pieces, self._category))

        # Piece list or empty notice
        if self._pieces:
            root.addWidget(
                _PieceList(self._pieces, self._category), 1)
        else:
            empty = QLabel("No pieces found for this item.")
            empty.setObjectName("placeholder_label")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            root.addWidget(empty, 1)

        # Footer
        footer = QFrame()
        footer.setObjectName("detail_footer")
        footer.setFixedHeight(54)
        fl = QHBoxLayout(footer)
        fl.setContentsMargins(16, 0, 16, 0)
        fl.addStretch()

        close_btn = Btn("Close", "fa5s.times", "secondary", size=36)
        close_btn.clicked.connect(self.reject)
        fl.addWidget(close_btn)

        root.addWidget(footer)