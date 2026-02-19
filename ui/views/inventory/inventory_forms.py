"""
inventory_forms.py
------------------
Add/Edit dialogs for all inventory categories:
  - SeriesFormDialog    (Costume Series)
  - ChemiseFormDialog   (Shirts)
  - ChaussureFormDialog (Shoes)
  - AccessoireFormDialog (Accessories)

Each dialog:
  • Validates required fields (red border + tooltip on error)
  • Emits  saved(dict)  on accept
  • Can be pre-filled for edit mode via  set_data(dict)

Usage:
    dlg = SeriesFormDialog(parent=self)
    dlg.saved.connect(self._on_series_saved)
    dlg.exec()
"""

from __future__ import annotations

import os
from PyQt6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QTextEdit, QComboBox, QSpinBox, QDoubleSpinBox,
    QCheckBox, QFileDialog, QFrame, QScrollArea, QGridLayout,
    QPushButton, QButtonGroup, QRadioButton, QSizePolicy,
)
from PyQt6.QtCore import Qt, pyqtSignal, QDate
from PyQt6.QtGui import QFont, QPixmap, QColor, QPainter, QPainterPath

from ui.widgets.action_buttons import Btn, Footer


# ══════════════════════════════════════════════════════════════
#  SHARED PRIMITIVES
# ══════════════════════════════════════════════════════════════

PRIMARY  = "#1C2C55"
BORDER   = "#DEE2E6"
BG_INPUT = "#F8F9FA"
ERROR    = "#DC3545"
TEXT     = "#212529"
MUTED    = "#6C757D"


def _label(text: str, required: bool = False) -> QLabel:
    """Section / field label."""
    star = "  <span style='color:#DC3545;'>*</span>" if required else ""
    lbl = QLabel(f"{text}{star}")
    lbl.setTextFormat(Qt.TextFormat.RichText)
    lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Medium))
    lbl.setStyleSheet(f"color: {TEXT}; background: transparent;")
    return lbl


def _section_title(text: str) -> QLabel:
    lbl = QLabel(text.upper())
    lbl.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
    lbl.setStyleSheet(f"color: {PRIMARY}; background: transparent; letter-spacing: 0.8px;")
    return lbl


def _divider() -> QFrame:
    f = QFrame()
    f.setFrameShape(QFrame.Shape.HLine)
    f.setStyleSheet(f"background: {BORDER}; border: none;")
    f.setFixedHeight(1)
    return f


INPUT_STYLE = f"""
    QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit {{
        background: {BG_INPUT};
        border: 1.5px solid {BORDER};
        border-radius: 7px;
        padding: 8px 12px;
        font-size: 13px;
        font-family: Segoe UI;
        color: {TEXT};
        selection-background-color: {PRIMARY};
    }}
    QLineEdit:focus, QComboBox:focus, QSpinBox:focus,
    QDoubleSpinBox:focus, QTextEdit:focus {{
        border-color: {PRIMARY};
        background: white;
    }}
    QComboBox::drop-down {{
        border: none;
        width: 28px;
    }}
    QComboBox::down-arrow {{
        width: 12px;
        height: 12px;
    }}
    QComboBox QAbstractItemView {{
        background: white;
        border: 1px solid {BORDER};
        border-radius: 6px;
        selection-background-color: #EEF2FF;
        selection-color: {PRIMARY};
        padding: 4px;
    }}
    QSpinBox::up-button, QSpinBox::down-button,
    QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {{
        background: {BORDER};
        border-radius: 3px;
        width: 20px;
    }}
"""

def _mark_error(widget: QWidget, error: bool = True):
    """Toggle red border on a field to indicate validation error."""
    if isinstance(widget, (QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit)):
        border = ERROR if error else BORDER
        widget.setStyleSheet(
            widget.styleSheet().replace(
                f"border: 1.5px solid {BORDER}",
                f"border: 1.5px solid {border}",
            )
        )


# ══════════════════════════════════════════════════════════════
#  BASE DIALOG
# ══════════════════════════════════════════════════════════════

class _BaseFormDialog(QDialog):
    """
    Shared shell for all inventory forms.

    Provides:
      - Blue header strip with icon + title + category tag
      - Scrollable form body
      - Footer with Cancel / Save
    """

    saved = pyqtSignal(dict)

    def __init__(self, title: str, subtitle: str,
                 icon: str = "fa5s.plus",
                 width: int = 520, parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.WindowTitleHint |
                            Qt.WindowType.WindowCloseButtonHint)
        self.setModal(True)
        self.setMinimumWidth(width)
        self.setStyleSheet("QDialog { background: #F5F7FA; }")

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Header ──────────────────────────────────────────────
        header = self._build_header(title, subtitle, icon)
        root.addWidget(header)

        # ── Scrollable body ─────────────────────────────────────
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("""
            QScrollArea { background: #F5F7FA; border: none; }
            QScrollBar:vertical { background: #EEF0F4; width: 6px; border-radius: 3px; }
            QScrollBar::handle:vertical { background: #C8CDD6; border-radius: 3px; min-height: 30px; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        """)

        body_container = QWidget()
        body_container.setStyleSheet("background: #F5F7FA;")
        self._body = QVBoxLayout(body_container)
        self._body.setContentsMargins(28, 24, 28, 8)
        self._body.setSpacing(20)
        self._build_form()
        self._body.addStretch()

        scroll.setWidget(body_container)
        root.addWidget(scroll, 1)

        # ── Footer ──────────────────────────────────────────────
        footer = Footer("save_cancel", self)
        footer.cancel.connect(self.reject)
        footer.save.connect(self._on_save)
        root.addWidget(footer)

        self.adjustSize()

    def _build_header(self, title: str, subtitle: str, icon_name: str) -> QWidget:
        w = QWidget()
        w.setFixedHeight(80)
        w.setStyleSheet(f"""
            QWidget {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {PRIMARY}, stop:1 #2A4070);
                border-bottom: none;
            }}
        """)

        lay = QHBoxLayout(w)
        lay.setContentsMargins(28, 0, 28, 0)
        lay.setSpacing(16)

        # Icon circle
        try:
            import qtawesome as qta
            icon_lbl = QLabel()
            icon_lbl.setPixmap(qta.icon(icon_name, color="white").pixmap(28, 28))
            icon_lbl.setFixedSize(50, 50)
            icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            icon_lbl.setStyleSheet("""
                background: rgba(255,255,255,0.18);
                border-radius: 25px;
                padding: 0px;
            """)
            lay.addWidget(icon_lbl)
        except Exception:
            pass

        # Title + subtitle
        txt = QVBoxLayout()
        txt.setSpacing(2)

        t = QLabel(title)
        t.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        t.setStyleSheet("color: white; background: transparent;")
        txt.addWidget(t)

        s = QLabel(subtitle)
        s.setFont(QFont("Segoe UI", 11))
        s.setStyleSheet("color: rgba(255,255,255,0.65); background: transparent;")
        txt.addWidget(s)

        lay.addLayout(txt)
        lay.addStretch()
        return w

    def _card(self) -> tuple[QWidget, QVBoxLayout]:
        """Return a white card + its inner layout."""
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background: white;
                border: 1px solid #E4E8EE;
                border-radius: 10px;
            }
        """)
        inner = QVBoxLayout(card)
        inner.setContentsMargins(20, 18, 20, 20)
        inner.setSpacing(14)
        return card, inner

    def _field(self, layout: QVBoxLayout, label: str,
               widget: QWidget, required: bool = False):
        """Add a labelled field to a layout."""
        layout.addWidget(_label(label, required))
        layout.addWidget(widget)

    def _build_form(self):
        """Override in subclasses to populate self._body."""
        raise NotImplementedError

    def _on_save(self):
        """Override in subclasses to validate + emit saved(dict)."""
        raise NotImplementedError

    def _apply_input_style(self, widget: QWidget):
        widget.setStyleSheet(INPUT_STYLE)
        return widget

    def _line(self, placeholder: str = "", max_len: int = 200) -> QLineEdit:
        w = QLineEdit()
        w.setPlaceholderText(placeholder)
        w.setMaxLength(max_len)
        w.setFixedHeight(40)
        w.setStyleSheet(INPUT_STYLE)
        return w

    def _combo(self, items: list[str]) -> QComboBox:
        w = QComboBox()
        w.addItems(items)
        w.setFixedHeight(40)
        w.setStyleSheet(INPUT_STYLE)
        return w

    def _spin(self, min_v: int = 0, max_v: int = 9999,
              value: int = 1, suffix: str = "") -> QSpinBox:
        w = QSpinBox()
        w.setRange(min_v, max_v)
        w.setValue(value)
        w.setFixedHeight(40)
        if suffix:
            w.setSuffix(f" {suffix}")
        w.setStyleSheet(INPUT_STYLE)
        return w

    def _dspin(self, min_v: float = 0.0, max_v: float = 999999.0,
               value: float = 0.0, suffix: str = "") -> QDoubleSpinBox:
        w = QDoubleSpinBox()
        w.setRange(min_v, max_v)
        w.setValue(value)
        w.setDecimals(2)
        w.setFixedHeight(40)
        if suffix:
            w.setSuffix(f" {suffix}")
        w.setStyleSheet(INPUT_STYLE)
        return w

    def _textarea(self, placeholder: str = "", height: int = 80) -> QTextEdit:
        w = QTextEdit()
        w.setPlaceholderText(placeholder)
        w.setFixedHeight(height)
        w.setStyleSheet(INPUT_STYLE)
        return w

    def set_data(self, data: dict):
        """Pre-fill fields for edit mode. Override in subclasses."""
        pass


# ══════════════════════════════════════════════════════════════
#  1. COSTUME SERIES
# ══════════════════════════════════════════════════════════════

class SeriesFormDialog(_BaseFormDialog):
    """
    Add / Edit a Costume Series.

    Fields:
      • Series Name *      • Color *
      • Costume Type *     • Default Rental Price / day
      • Purchase Cost      • Notes
      • Photo              • Size range (from / to)
    """

    def __init__(self, parent=None):
        super().__init__(
            title="New Costume Series",
            subtitle="Ajouter une nouvelle série de costumes",
            icon="fa5s.tshirt",
            width=560,
            parent=parent,
        )

    def _build_form(self):
        # ── Card 1: Basic Info ───────────────────────────────────
        card, inner = self._card()
        inner.addWidget(_section_title("Basic Information"))
        inner.addWidget(_divider())

        # Name + Color in a 2-col row
        row = QHBoxLayout()
        row.setSpacing(14)
        col1 = QVBoxLayout(); col1.setSpacing(6)
        col2 = QVBoxLayout(); col2.setSpacing(6)

        col1.addWidget(_label("Series Name", required=True))
        self._name = self._line("e.g. Classic Navy Blue")
        col1.addWidget(self._name)

        col2.addWidget(_label("Color", required=True))
        self._color = self._line("e.g. Navy Blue")
        col2.addWidget(self._color)

        row.addLayout(col1); row.addLayout(col2)
        inner.addLayout(row)

        # Type radios
        inner.addWidget(_label("Costume Type", required=True))
        type_row = QHBoxLayout(); type_row.setSpacing(20)
        self._type_group = QButtonGroup(self)
        for idx, label in enumerate(["2-Piece (Veste + Pantalon)",
                                     "3-Piece (Veste + Pantalon + Gilet)"]):
            rb = QRadioButton(label)
            rb.setFont(QFont("Segoe UI", 12))
            rb.setStyleSheet(f"""
                QRadioButton {{ color: {TEXT}; background: transparent; spacing: 8px; }}
                QRadioButton::indicator {{ width: 16px; height: 16px; }}
                QRadioButton::indicator:checked {{ background: {PRIMARY};
                    border: 2px solid {PRIMARY}; border-radius: 8px; }}
                QRadioButton::indicator:unchecked {{ background: white;
                    border: 2px solid {BORDER}; border-radius: 8px; }}
            """)
            self._type_group.addButton(rb, idx)
            type_row.addWidget(rb)
        self._type_group.button(0).setChecked(True)
        type_row.addStretch()
        inner.addLayout(type_row)

        self._body.addWidget(card)

        # ── Card 2: Sizes ────────────────────────────────────────
        card2, inner2 = self._card()
        inner2.addWidget(_section_title("Piece Generation"))
        inner2.addWidget(_divider())

        hint = QLabel("Pieces (veste + pantalon) will be auto-generated for each selected size.")
        hint.setFont(QFont("Segoe UI", 11))
        hint.setWordWrap(True)
        hint.setStyleSheet(f"color: {MUTED}; background: transparent;")
        inner2.addWidget(hint)

        # Size checkboxes — standard Algerian suit sizes
        sizes = [44, 46, 48, 50, 52, 54, 56, 58, 60, 62, 64, 66]
        inner2.addWidget(_label("Select Sizes"))
        grid = QGridLayout(); grid.setSpacing(8)
        self._size_checks: dict[int, QCheckBox] = {}
        for i, sz in enumerate(sizes):
            cb = QCheckBox(str(sz))
            cb.setFont(QFont("Segoe UI", 12))
            cb.setStyleSheet(f"""
                QCheckBox {{ color: {TEXT}; background: transparent; spacing: 6px; }}
                QCheckBox::indicator {{ width: 16px; height: 16px; border-radius: 4px;
                    border: 2px solid {BORDER}; background: white; }}
                QCheckBox::indicator:checked {{ background: {PRIMARY}; border-color: {PRIMARY}; }}
            """)
            # Default-check the most common sizes
            if sz in (48, 50, 52, 54, 56):
                cb.setChecked(True)
            self._size_checks[sz] = cb
            grid.addWidget(cb, i // 6, i % 6)
        inner2.addLayout(grid)

        self._body.addWidget(card2)

        # ── Card 3: Financials ───────────────────────────────────
        card3, inner3 = self._card()
        inner3.addWidget(_section_title("Financial Details  (optional)"))
        inner3.addWidget(_divider())

        row2 = QHBoxLayout(); row2.setSpacing(14)
        col3 = QVBoxLayout(); col3.setSpacing(6)
        col4 = QVBoxLayout(); col4.setSpacing(6)

        col3.addWidget(_label("Rental Price / Day"))
        self._price = self._dspin(suffix="DZD")
        col3.addWidget(self._price)

        col4.addWidget(_label("Purchase Cost"))
        self._cost = self._dspin(suffix="DZD")
        col4.addWidget(self._cost)

        row2.addLayout(col3); row2.addLayout(col4)
        inner3.addLayout(row2)

        inner3.addWidget(_label("Notes"))
        self._notes = self._textarea("Additional notes about this series...")
        inner3.addWidget(self._notes)

        self._body.addWidget(card3)

        # ── Card 4: Photo ────────────────────────────────────────
        card4, inner4 = self._card()
        inner4.addWidget(_section_title("Photo  (optional)"))
        inner4.addWidget(_divider())

        photo_row = QHBoxLayout(); photo_row.setSpacing(16)

        self._photo_preview = QLabel()
        self._photo_preview.setFixedSize(80, 80)
        self._photo_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._photo_preview.setStyleSheet(f"""
            background: {BG_INPUT};
            border: 2px dashed {BORDER};
            border-radius: 8px;
            color: {MUTED};
            font-size: 28px;
        """)
        self._photo_preview.setText("📷")
        self._photo_path: str = ""

        pick_btn = Btn("Choose Photo", "fa5s.image", "secondary", size=36)
        pick_btn.clicked.connect(self._pick_photo)

        self._photo_name_lbl = QLabel("No file selected")
        self._photo_name_lbl.setFont(QFont("Segoe UI", 11))
        self._photo_name_lbl.setStyleSheet(f"color: {MUTED}; background: transparent;")

        photo_row.addWidget(self._photo_preview)
        photo_info = QVBoxLayout(); photo_info.setSpacing(8)
        photo_info.addWidget(pick_btn)
        photo_info.addWidget(self._photo_name_lbl)
        photo_info.addStretch()
        photo_row.addLayout(photo_info)
        photo_row.addStretch()
        inner4.addLayout(photo_row)
        self._body.addWidget(card4)

    def _pick_photo(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Photo", "",
            "Images (*.png *.jpg *.jpeg *.webp *.bmp)"
        )
        if path:
            self._photo_path = path
            self._photo_name_lbl.setText(os.path.basename(path))
            px = QPixmap(path).scaled(
                80, 80,
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            self._photo_preview.setPixmap(px)
            self._photo_preview.setText("")

    def _on_save(self):
        errors = False

        name = self._name.text().strip()
        if not name:
            self._name.setStyleSheet(INPUT_STYLE + f"border: 1.5px solid {ERROR};")
            errors = True
        else:
            self._name.setStyleSheet(INPUT_STYLE)

        color = self._color.text().strip()
        if not color:
            self._color.setStyleSheet(INPUT_STYLE + f"border: 1.5px solid {ERROR};")
            errors = True
        else:
            self._color.setStyleSheet(INPUT_STYLE)

        selected_sizes = [sz for sz, cb in self._size_checks.items() if cb.isChecked()]
        if not selected_sizes:
            errors = True  # Could highlight grid area

        if errors:
            return

        type_map = {0: "2-piece", 1: "3-piece"}
        self.saved.emit({
            "series_name":          name,
            "color":                color,
            "costume_type":         type_map[self._type_group.checkedId()],
            "default_rental_price": self._price.value() or None,
            "purchase_cost":        self._cost.value() or None,
            "notes":                self._notes.toPlainText().strip() or None,
            "photo_path":           self._photo_path or None,
            "sizes":                selected_sizes,
        })
        self.accept()

    def set_data(self, data: dict):
        self._name.setText(data.get("series_name", ""))
        self._color.setText(data.get("color", ""))
        t = {"3-piece": 1}.get(data.get("costume_type", "2-piece"), 0)
        self._type_group.button(t).setChecked(True)
        if data.get("default_rental_price"):
            self._price.setValue(float(data["default_rental_price"]))
        if data.get("purchase_cost"):
            self._cost.setValue(float(data["purchase_cost"]))
        self._notes.setPlainText(data.get("notes", ""))


# ══════════════════════════════════════════════════════════════
#  2. CHEMISE
# ══════════════════════════════════════════════════════════════

class ChemiseFormDialog(_BaseFormDialog):
    """Add / Edit a Chemise (shirt) model."""

    _SIZES = ["XS", "S", "M", "L", "XL", "2XL", "3XL"]

    def __init__(self, parent=None):
        super().__init__(
            title="New Chemise",
            subtitle="Ajouter un nouveau modèle de chemise",
            icon="fa5s.tshirt",
            width=520,
            parent=parent,
        )

    def _build_form(self):
        # ── Card 1: Identity ─────────────────────────────────────
        card, inner = self._card()
        inner.addWidget(_section_title("Chemise Details"))
        inner.addWidget(_divider())

        row = QHBoxLayout(); row.setSpacing(14)
        col1 = QVBoxLayout(); col1.setSpacing(6)
        col2 = QVBoxLayout(); col2.setSpacing(6)

        col1.addWidget(_label("Model Name", required=True))
        self._name = self._line("e.g. Slim Fit White")
        col1.addWidget(self._name)

        col2.addWidget(_label("Color", required=True))
        self._color = self._line("e.g. White")
        col2.addWidget(self._color)

        row.addLayout(col1); row.addLayout(col2)
        inner.addLayout(row)

        self._body.addWidget(card)

        # ── Card 2: Sizes & Quantities ───────────────────────────
        card2, inner2 = self._card()
        inner2.addWidget(_section_title("Sizes & Stock"))
        inner2.addWidget(_divider())

        hint = QLabel("Check each available size and set the quantity in stock.")
        hint.setFont(QFont("Segoe UI", 11))
        hint.setWordWrap(True)
        hint.setStyleSheet(f"color: {MUTED}; background: transparent;")
        inner2.addWidget(hint)

        self._size_rows: dict[str, tuple[QCheckBox, QSpinBox]] = {}
        grid = QGridLayout(); grid.setSpacing(10)
        grid.setColumnStretch(1, 1)

        for i, sz in enumerate(self._SIZES):
            cb = QCheckBox(sz)
            cb.setFont(QFont("Segoe UI", 12, QFont.Weight.Medium))
            cb.setFixedWidth(70)
            cb.setStyleSheet(f"""
                QCheckBox {{ color: {TEXT}; background: transparent; spacing: 6px; }}
                QCheckBox::indicator {{ width: 16px; height: 16px; border-radius: 4px;
                    border: 2px solid {BORDER}; background: white; }}
                QCheckBox::indicator:checked {{ background: {PRIMARY}; border-color: {PRIMARY}; }}
            """)

            spin = self._spin(0, 999, 1, "pcs")
            spin.setFixedHeight(36)
            spin.setEnabled(False)
            cb.toggled.connect(spin.setEnabled)

            self._size_rows[sz] = (cb, spin)
            grid.addWidget(cb, i, 0)
            grid.addWidget(spin, i, 1)

        inner2.addLayout(grid)
        self._body.addWidget(card2)

        # ── Card 3: Notes ────────────────────────────────────────
        card3, inner3 = self._card()
        inner3.addWidget(_section_title("Additional Notes  (optional)"))
        inner3.addWidget(_divider())
        self._notes = self._textarea("e.g. slim fit, French collar...")
        inner3.addWidget(self._notes)
        self._body.addWidget(card3)

    def _on_save(self):
        errors = False
        name = self._name.text().strip()
        if not name:
            self._name.setStyleSheet(INPUT_STYLE + f"border: 1.5px solid {ERROR};")
            errors = True
        else:
            self._name.setStyleSheet(INPUT_STYLE)

        color = self._color.text().strip()
        if not color:
            self._color.setStyleSheet(INPUT_STYLE + f"border: 1.5px solid {ERROR};")
            errors = True
        else:
            self._color.setStyleSheet(INPUT_STYLE)

        sizes = {
            sz: spin.value()
            for sz, (cb, spin) in self._size_rows.items()
            if cb.isChecked()
        }
        if not sizes:
            errors = True

        if errors:
            return

        self.saved.emit({
            "name":  name,
            "color": color,
            "sizes": sizes,
            "notes": self._notes.toPlainText().strip() or None,
        })
        self.accept()

    def set_data(self, data: dict):
        self._name.setText(data.get("name", ""))
        self._color.setText(data.get("color", ""))
        for sz, qty in data.get("sizes", {}).items():
            if sz in self._size_rows:
                cb, spin = self._size_rows[sz]
                cb.setChecked(True)
                spin.setValue(qty)
        self._notes.setPlainText(data.get("notes", ""))


# ══════════════════════════════════════════════════════════════
#  3. CHAUSSURES
# ══════════════════════════════════════════════════════════════

class ChaussureFormDialog(_BaseFormDialog):
    """Add / Edit a Chaussures (shoes) model."""

    _POINTURES = list(range(38, 47))   # 38 → 46

    def __init__(self, parent=None):
        super().__init__(
            title="New Chaussures",
            subtitle="Ajouter un nouveau modèle de chaussures",
            icon="fa5s.shoe-prints",
            width=520,
            parent=parent,
        )

    def _build_form(self):
        # ── Card 1: Identity ─────────────────────────────────────
        card, inner = self._card()
        inner.addWidget(_section_title("Shoe Details"))
        inner.addWidget(_divider())

        row = QHBoxLayout(); row.setSpacing(14)
        col1 = QVBoxLayout(); col1.setSpacing(6)
        col2 = QVBoxLayout(); col2.setSpacing(6)

        col1.addWidget(_label("Model Name", required=True))
        self._name = self._line("e.g. Classic Black Oxford")
        col1.addWidget(self._name)

        col2.addWidget(_label("Color", required=True))
        self._color = self._line("e.g. Black")
        col2.addWidget(self._color)

        row.addLayout(col1); row.addLayout(col2)
        inner.addLayout(row)

        self._body.addWidget(card)

        # ── Card 2: Pointures & Quantities ───────────────────────
        card2, inner2 = self._card()
        inner2.addWidget(_section_title("Pointures & Stock"))
        inner2.addWidget(_divider())

        hint = QLabel("Select available shoe sizes and set the quantity for each.")
        hint.setFont(QFont("Segoe UI", 11))
        hint.setWordWrap(True)
        hint.setStyleSheet(f"color: {MUTED}; background: transparent;")
        inner2.addWidget(hint)

        self._size_rows: dict[int, tuple[QCheckBox, QSpinBox]] = {}

        # Layout in 2 columns to save vertical space
        grid = QGridLayout(); grid.setSpacing(10)
        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(3, 1)
        cols = 2

        for i, sz in enumerate(self._POINTURES):
            col_offset = (i % cols) * 2
            row_idx = i // cols

            cb = QCheckBox(f"EU {sz}")
            cb.setFont(QFont("Segoe UI", 12, QFont.Weight.Medium))
            cb.setFixedWidth(80)
            cb.setStyleSheet(f"""
                QCheckBox {{ color: {TEXT}; background: transparent; spacing: 6px; }}
                QCheckBox::indicator {{ width: 16px; height: 16px; border-radius: 4px;
                    border: 2px solid {BORDER}; background: white; }}
                QCheckBox::indicator:checked {{ background: {PRIMARY}; border-color: {PRIMARY}; }}
            """)

            spin = self._spin(0, 99, 1, "pcs")
            spin.setFixedHeight(36)
            spin.setEnabled(False)
            cb.toggled.connect(spin.setEnabled)

            self._size_rows[sz] = (cb, spin)
            grid.addWidget(cb,   row_idx, col_offset)
            grid.addWidget(spin, row_idx, col_offset + 1)

        inner2.addLayout(grid)
        self._body.addWidget(card2)

        # ── Card 3: Notes ────────────────────────────────────────
        card3, inner3 = self._card()
        inner3.addWidget(_section_title("Additional Notes  (optional)"))
        inner3.addWidget(_divider())
        self._notes = self._textarea("e.g. leather sole, lacets inclus...")
        inner3.addWidget(self._notes)
        self._body.addWidget(card3)

    def _on_save(self):
        errors = False
        name = self._name.text().strip()
        if not name:
            self._name.setStyleSheet(INPUT_STYLE + f"border: 1.5px solid {ERROR};")
            errors = True
        else:
            self._name.setStyleSheet(INPUT_STYLE)

        color = self._color.text().strip()
        if not color:
            self._color.setStyleSheet(INPUT_STYLE + f"border: 1.5px solid {ERROR};")
            errors = True
        else:
            self._color.setStyleSheet(INPUT_STYLE)

        sizes = {
            sz: spin.value()
            for sz, (cb, spin) in self._size_rows.items()
            if cb.isChecked()
        }
        if not sizes:
            errors = True

        if errors:
            return

        self.saved.emit({
            "name":  name,
            "color": color,
            "sizes": sizes,
            "notes": self._notes.toPlainText().strip() or None,
        })
        self.accept()

    def set_data(self, data: dict):
        self._name.setText(data.get("name", ""))
        self._color.setText(data.get("color", ""))
        for sz, qty in data.get("sizes", {}).items():
            if sz in self._size_rows:
                cb, spin = self._size_rows[sz]
                cb.setChecked(True)
                spin.setValue(qty)
        self._notes.setPlainText(data.get("notes", ""))


# ══════════════════════════════════════════════════════════════
#  4. ACCESSOIRE
# ══════════════════════════════════════════════════════════════

class AccessoireFormDialog(_BaseFormDialog):
    """Add / Edit an Accessoire (bow tie, tie, flower, etc.)."""

    _TYPES = ["Papillon", "Nœud Papillon", "Cravate", "Fleur", "Pochette", "Boutons de manchette"]

    def __init__(self, parent=None):
        super().__init__(
            title="New Accessoire",
            subtitle="Ajouter un nouvel accessoire",
            icon="fa5s.star",
            width=480,
            parent=parent,
        )

    def _build_form(self):
        card, inner = self._card()
        inner.addWidget(_section_title("Accessoire Details"))
        inner.addWidget(_divider())

        # Type dropdown
        inner.addWidget(_label("Type", required=True))
        self._type = self._combo(self._TYPES)
        inner.addWidget(self._type)

        # Color + Qty row
        row = QHBoxLayout(); row.setSpacing(14)
        col1 = QVBoxLayout(); col1.setSpacing(6)
        col2 = QVBoxLayout(); col2.setSpacing(6)

        col1.addWidget(_label("Color", required=True))
        self._color = self._line("e.g. Black, Navy Blue, Ivory...")
        col1.addWidget(self._color)

        col2.addWidget(_label("Quantity in Stock", required=True))
        self._qty = self._spin(1, 9999, 1, "pcs")
        col2.addWidget(self._qty)

        row.addLayout(col1); row.addLayout(col2)
        inner.addLayout(row)

        self._body.addWidget(card)

        # Notes card
        card2, inner2 = self._card()
        inner2.addWidget(_section_title("Notes  (optional)"))
        inner2.addWidget(_divider())
        self._notes = self._textarea("e.g. avec clip, ajustable, lot de 3...")
        inner2.addWidget(self._notes)
        self._body.addWidget(card2)

    def _on_save(self):
        color = self._color.text().strip()
        if not color:
            self._color.setStyleSheet(INPUT_STYLE + f"border: 1.5px solid {ERROR};")
            return
        self._color.setStyleSheet(INPUT_STYLE)

        self.saved.emit({
            "type":     self._type.currentText(),
            "color":    color,
            "quantity": self._qty.value(),
            "notes":    self._notes.toPlainText().strip() or None,
        })
        self.accept()

    def set_data(self, data: dict):
        idx = self._TYPES.index(data.get("type", self._TYPES[0])) \
              if data.get("type") in self._TYPES else 0
        self._type.setCurrentIndex(idx)
        self._color.setText(data.get("color", ""))
        self._qty.setValue(data.get("quantity", 1))
        self._notes.setPlainText(data.get("notes", ""))


# ══════════════════════════════════════════════════════════════
#  QUICK DEMO
# ══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout

    app = QApplication(sys.argv)
    app.setStyleSheet("* { font-family: 'Segoe UI'; }")

    win = QWidget()
    win.setWindowTitle("Inventory Forms — Demo")
    win.setStyleSheet("background: #F0F2F5;")
    lay = QVBoxLayout(win)
    lay.setSpacing(10)
    lay.setContentsMargins(20, 20, 20, 20)

    def show(dlg_cls):
        dlg = dlg_cls()
        dlg.saved.connect(lambda d: print(f"✅ Saved: {d}"))
        dlg.exec()

    for label, cls in [
        ("New Costume Series", SeriesFormDialog),
        ("New Chemise",        ChemiseFormDialog),
        ("New Chaussures",     ChaussureFormDialog),
        ("New Accessoire",     AccessoireFormDialog),
    ]:
        from ui.widgets.action_buttons import Btn
        btn = Btn(label, "fa5s.plus", "primary", size=40)
        btn.clicked.connect(lambda checked, c=cls: show(c))
        lay.addWidget(btn)

    win.resize(400, 280)
    win.show()
    sys.exit(app.exec())