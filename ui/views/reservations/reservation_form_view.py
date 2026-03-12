"""
reservation_form_view.py  —  v5  (Per-Type Piece Selector)
----------------------------------------------------------
Piece selection redesigned as a structured table — one row per piece type.
Cascading dropdowns:  Series/Name  →  Size  →  Piece ID  (auto-resolved)

Piece types:  Jacket · Vest · Pants · Chemise · Shoes · Accessoire

Data IDs mirror inventory_view.py exactly:
  costumes   → s15, s7, s3, s11  (pieces: s15j46, s15v46, s15p46 …)
  chemises   → ch1, ch2, ch3     (pieces: ch1-M-1 …)
  chaussures → sh1, sh2          (pieces: sh1-40 …)
  accessoires→ ac1-ac5           (pieces: ac1-1 …)
"""
from __future__ import annotations

import qtawesome as qta
from datetime import date as _PyDate

from PyQt6.QtCore    import Qt, pyqtSignal, QDate, QSize
from PyQt6.QtGui     import QFont
from PyQt6.QtWidgets import (
    QWidget, QFrame, QScrollArea,
    QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QTextEdit,
    QDoubleSpinBox, QSpinBox, QPushButton, QComboBox,
    QButtonGroup, QCompleter, QSizePolicy, QListView,
)

from ui.widgets.action_buttons import Btn, btn_add_piece
from ui.widgets.status_badge   import StatusBadge
from ui.widgets.date_range_selector import DateRangeSelector

# ─────────────────────────────────────────────────────────────────────────────
#  DESIGN TOKENS
# ─────────────────────────────────────────────────────────────────────────────
_PRIMARY    = "#1C2C55"
_HEADER_BG  = "#243350"       # matches #pieces_table_header in style.qss
_BORDER     = "#E2E8F0"
_TEXT_MUTE  = "#64748B"
_BG_PANEL   = "#F8FAFC"
_MAX_PANTS_SHORTEN_CM = 10
_MAX_PANTS_EXTEND_CM  = 2
_AVAILABILITY_CACHE: dict[tuple[str, str, str], list[dict]] = {}

# ─────────────────────────────────────────────────────────────────────────────
#  STUB INVENTORY  (mirrors inventory_view.py sample data exactly)
# ─────────────────────────────────────────────────────────────────────────────

# Extras pricing (costume pieces are priced per-series, not individually)
_EXTRA_PRICE = {
    "Chemise": 1000, "Shoes": 1000, "Accessoire": 0,
}
_COSTUME_TYPES = {"Jacket", "Vest", "Pants"}

_STUB_COSTUMES = [
    {"id": "s15", "name": "Classic Navy Blue", "type": "3-piece", "price": 6000,
     "pieces": [
         {"display_id": "s15v46", "piece_type": "Vest",   "size": 46, "status": "available"},
         {"display_id": "s15p46", "piece_type": "Pants",  "size": 46, "status": "rented",
          "current_length": 100, "condition": "Good", "modifications_count": 1},
         {"display_id": "s15j46", "piece_type": "Jacket", "size": 46, "status": "available"},
         {"display_id": "s15v50", "piece_type": "Vest",   "size": 50, "status": "available"},
         {"display_id": "s15p50", "piece_type": "Pants",  "size": 50, "status": "cleaning",
          "current_length": 104, "condition": "Fair", "modifications_count": 1},
         {"display_id": "s15j50", "piece_type": "Jacket", "size": 50, "status": "rented"},
         {"display_id": "s15v54", "piece_type": "Vest",   "size": 54, "status": "available"},
         {"display_id": "s15p54", "piece_type": "Pants",  "size": 54, "status": "available",
          "current_length": 108, "condition": "Good", "modifications_count": 1},
         {"display_id": "s15j54", "piece_type": "Jacket", "size": 54, "status": "available"},
         {"display_id": "s15v58", "piece_type": "Vest",   "size": 58, "status": "damaged"},
         {"display_id": "s15p58", "piece_type": "Pants",  "size": 58, "status": "rented",
          "current_length": 112, "condition": "Good", "modifications_count": 2},
         {"display_id": "s15j58", "piece_type": "Jacket", "size": 58, "status": "available"},
     ]},
    {"id": "s7", "name": "Luxury Black Eve", "type": "3-piece", "price": 6000,
     "pieces": [
         {"display_id": "s7v44", "piece_type": "Vest",   "size": 44, "status": "available"},
         {"display_id": "s7p44", "piece_type": "Pants",  "size": 44, "status": "available",
          "current_length": 95, "condition": "Good", "modifications_count": 2},
         {"display_id": "s7j44", "piece_type": "Jacket", "size": 44, "status": "available"},
         {"display_id": "s7v48", "piece_type": "Vest",   "size": 48, "status": "rented"},
         {"display_id": "s7p48", "piece_type": "Pants",  "size": 48, "status": "rented",
          "current_length": 93, "condition": "Fair", "modifications_count": 3},
         {"display_id": "s7j48", "piece_type": "Jacket", "size": 48, "status": "rented"},
         {"display_id": "s7p54", "piece_type": "Pants",  "size": 54, "status": "available",
          "current_length": 105, "condition": "Good", "modifications_count": 0},
         {"display_id": "s7p50", "piece_type": "Pants",  "size": 50, "status": "available",
          "current_length": 99, "condition": "New", "modifications_count": 0},
     ]},
    {"id": "s3", "name": "Modern Gray", "type": "2-piece", "price": 4000,
     "pieces": [
         {"display_id": "s3v46", "piece_type": "Vest",  "size": 46, "status": "rented"},
         {"display_id": "s3p46", "piece_type": "Pants", "size": 46, "status": "rented",
          "current_length": 97, "condition": "Good", "modifications_count": 2},
         {"display_id": "s3v50", "piece_type": "Vest",  "size": 50, "status": "available"},
         {"display_id": "s3p50", "piece_type": "Pants", "size": 50, "status": "available",
          "current_length": 120, "condition": "Good", "modifications_count": 0},
         {"display_id": "s3v54", "piece_type": "Vest",  "size": 54, "status": "damaged"},
         {"display_id": "s3p54", "piece_type": "Pants", "size": 54, "status": "cleaning",
          "current_length": 109, "condition": "Fair", "modifications_count": 1},
     ]},
    {"id": "s11", "name": "Charcoal Classic", "type": "3-piece", "price": 6000,
     "pieces": [
         {"display_id": "s11v48", "piece_type": "Vest",   "size": 48, "status": "rented"},
         {"display_id": "s11p48", "piece_type": "Pants",  "size": 48, "status": "rented",
          "current_length": 98, "condition": "Good", "modifications_count": 2},
         {"display_id": "s11j48", "piece_type": "Jacket", "size": 48, "status": "rented"},
         {"display_id": "s11v52", "piece_type": "Vest",   "size": 52, "status": "cleaning"},
         {"display_id": "s11p52", "piece_type": "Pants",  "size": 52, "status": "rented",
          "current_length": 102, "condition": "Good", "modifications_count": 1},
         {"display_id": "s11j52", "piece_type": "Jacket", "size": 52, "status": "available"},
         {"display_id": "s11p44", "piece_type": "Pants",  "size": 44, "status": "available",
          "current_length": 92, "condition": "Fair", "modifications_count": 1},
         {"display_id": "s11p54", "piece_type": "Pants",  "size": 54, "status": "available",
          "current_length": 110, "condition": "Good", "modifications_count": 2},
         {"display_id": "s11p50", "piece_type": "Pants",  "size": 50, "status": "available",
          "current_length": 103, "condition": "Good", "modifications_count": 1},
     ]},
]

_STUB_CHEMISES = [
    {"id": "ch1", "name": "Slim Fit White",
     "pieces": [
         {"display_id": "ch1-XS-1", "size": "XS", "status": "available"},
         {"display_id": "ch1-XS-2", "size": "XS", "status": "available"},
         {"display_id": "ch1-S-1",  "size": "S",  "status": "available"},
         {"display_id": "ch1-M-1",  "size": "M",  "status": "available"},
         {"display_id": "ch1-L-1",  "size": "L",  "status": "rented"},
         {"display_id": "ch1-XL-1", "size": "XL", "status": "available"},
     ]},
    {"id": "ch2", "name": "Classic Oxford",
     "pieces": [
         {"display_id": "ch2-S",   "size": "S",   "status": "available"},
         {"display_id": "ch2-M",   "size": "M",   "status": "available"},
         {"display_id": "ch2-L",   "size": "L",   "status": "available"},
         {"display_id": "ch2-XL",  "size": "XL",  "status": "available"},
         {"display_id": "ch2-2XL", "size": "2XL", "status": "available"},
     ]},
    {"id": "ch3", "name": "Luxury Satin",
     "pieces": [
         {"display_id": "ch3-M",   "size": "M",   "status": "rented"},
         {"display_id": "ch3-XL",  "size": "XL",  "status": "available"},
         {"display_id": "ch3-2XL", "size": "2XL", "status": "available"},
     ]},
]

_STUB_CHAUSSURES = [
    {"id": "sh1", "name": "Classic Black Oxford",
     "pieces": [
         {"display_id": "sh1-40", "size": 40, "status": "available"},
         {"display_id": "sh1-41", "size": 41, "status": "available"},
         {"display_id": "sh1-42", "size": 42, "status": "rented"},
         {"display_id": "sh1-43", "size": 43, "status": "available"},
     ]},
    {"id": "sh2", "name": "Brown Derby",
     "pieces": [
         {"display_id": "sh2-41", "size": 41, "status": "rented"},
         {"display_id": "sh2-42", "size": 42, "status": "rented"},
         {"display_id": "sh2-43", "size": 43, "status": "rented"},
         {"display_id": "sh2-44", "size": 44, "status": "available"},
     ]},
]

_STUB_ACCESSOIRES = [
    {"id": "ac1", "type": "Nœud Papillon", "color": "Black",
     "pieces": [
         {"display_id": "ac1-1", "status": "available"},
         {"display_id": "ac1-2", "status": "available"},
         {"display_id": "ac1-3", "status": "rented"},
     ]},
    {"id": "ac2", "type": "Papillon", "color": "Navy Blue",
     "pieces": [
         {"display_id": "ac2-1", "status": "rented"},
         {"display_id": "ac2-3", "status": "available"},
     ]},
    {"id": "ac3", "type": "Cravate", "color": "Black",
     "pieces": [
         {"display_id": "ac3-1", "status": "available"},
         {"display_id": "ac3-2", "status": "available"},
         {"display_id": "ac3-3", "status": "available"},
         {"display_id": "ac3-4", "status": "available"},
     ]},
    {"id": "ac4", "type": "Cravate", "color": "Red",
     "pieces": [
         {"display_id": "ac4-1", "status": "rented"},
         {"display_id": "ac4-2", "status": "rented"},
     ]},
    {"id": "ac5", "type": "Fleur", "color": "White",
     "pieces": [
         {"display_id": "ac5-1", "status": "available"},
         {"display_id": "ac5-2", "status": "available"},
         {"display_id": "ac5-3", "status": "available"},
     ]},
]

_STUB_CLIENTS = [
    {"id": 1, "full_name": "Ahmed Ben Ali",   "phone": "+213 5 55 12 34 56"},
    {"id": 2, "full_name": "Mohamed Khelifi", "phone": "+213 6 61 98 76 54"},
    {"id": 3, "full_name": "Karim Boudiaf",   "phone": "+213 7 70 45 67 89"},
    {"id": 4, "full_name": "Sara Hamdi",      "phone": "+213 5 50 11 22 33"},
    {"id": 5, "full_name": "Nour Benali",     "phone": "+213 6 60 99 88 77"},
]


def _get_clients() -> list[dict]:
    # Keep UI client source stable and deduplicated for completer/search.
    deduped: list[dict] = []
    seen: set[tuple[str, str]] = set()
    for client in _STUB_CLIENTS:
        name = str(client.get("full_name", "")).strip()
        phone = str(client.get("phone", "")).strip()
        key = (name.casefold(), phone)
        if not name or key in seen:
            continue
        seen.add(key)
        deduped.append({
            "id": client.get("id"),
            "full_name": name,
            "phone": phone,
        })
    return deduped


def _money_text(value: float | int, *, free_text: str = "Free") -> str:
    amount = float(value)
    if amount <= 0:
        return free_text
    return f"{amount:,.0f} DZD"


def _condition_rank(condition: str) -> int:
    return {
        "new": 0,
        "good": 1,
        "fair": 2,
        "damaged": 8,
        "lost": 9,
    }.get((condition or "").lower(), 7)


def _size_sort_key(value: str | int):
    text = str(value).upper()

    size_order = {
        "XS": 0,
        "S": 1,
        "M": 2,
        "L": 3,
        "XL": 4,
        "2XL": 5,
        "3XL": 6,
        "4XL": 7
    }

    if text.isdigit():
        return (0, int(text))  # numeric sizes first

    if text in size_order:
        return (1, size_order[text])  # clothing sizes in correct order

    return (2, text)  # other text

def _build_pants_match(piece: dict, desired_length: int) -> dict | None:
    current_length = piece.get("current_length")
    if current_length is None:
        return None

    condition = piece.get("condition", "Good")
    if condition.lower() in {"damaged", "lost"}:
        return None

    length_diff = current_length - desired_length
    if length_diff > _MAX_PANTS_SHORTEN_CM or length_diff < -_MAX_PANTS_EXTEND_CM:
        return None

    abs_diff = abs(length_diff)
    modifications_count = int(piece.get("modifications_count", 0))

    if abs_diff == 0:
        priority = "Exact"
        priority_order = 0
        match_display = f"✓ Exact ({current_length}cm)"
    elif 0 < abs_diff <= 2 and length_diff >= 0:
        priority = "Close"
        priority_order = 1
        match_display = f"≈ Close ({current_length}cm, ±{abs_diff}cm)"
    elif length_diff > 0:
        priority = "Can shorten"
        priority_order = 2
        match_display = f"↓ Can shorten ({current_length}cm)"
    else:
        priority = "Needs extension"
        priority_order = 3
        match_display = f"↑ Needs extension ({current_length}cm, +{abs_diff}cm)"

    return {
        **piece,
        "desired_length": desired_length,
        "length_diff": length_diff,
        "abs_diff": abs_diff,
        "priority": priority,
        "priority_order": priority_order,
        "match_display": match_display,
        "condition_rank": _condition_rank(condition),
        "modifications_count": modifications_count,
    }


def _describe_pants_candidate(piece: dict, desired_length: int | None) -> dict | None:
    current_length = piece.get("current_length")
    if current_length is None:
        return None

    condition = piece.get("condition", "Good")
    if condition.lower() in {"damaged", "lost"}:
        return None

    modifications_count = int(piece.get("modifications_count", 0))
    base = {
        **piece,
        "current_length": current_length,
        "condition": condition,
        "condition_rank": _condition_rank(condition),
        "modifications_count": modifications_count,
    }

    if desired_length is None:
        return {
            **base,
            "desired_length": None,
            "length_diff": None,
            "abs_diff": 999,
            "priority": "Length only",
            "priority_order": 4,
            "match_display": f"Length {current_length}cm",
            "selectable": True,
        }

    match = _build_pants_match(piece, desired_length)
    if match is not None:
        return {
            **match,
            "selectable": True,
        }

    length_diff = current_length - desired_length
    abs_diff = abs(length_diff)
    if length_diff > 0:
        match_display = f"⚠ Too long ({current_length}cm, -{length_diff}cm)"
    else:
        match_display = f"⚠ Too short ({current_length}cm, +{abs_diff}cm)"

    return {
        **base,
        "desired_length": desired_length,
        "length_diff": length_diff,
        "abs_diff": abs_diff,
        "priority": "Out of range",
        "priority_order": 5,
        "match_display": match_display,
        "selectable": False,
    }


def _rank_pants_options(
    pants: list[dict],
    size: str | int,
    desired_length: int,
    limit: int | None = None,
) -> list[dict]:
    ranked: list[dict] = []
    size_text = str(size)

    for piece in pants:
        if str(piece.get("size")) != size_text:
            continue

        candidate = _build_pants_match(piece, desired_length)
        if candidate is None:
            continue

        ranked.append(candidate)

    ranked.sort(key=lambda item: (
        item["priority_order"],
        item["abs_diff"],
        item["modifications_count"],
        item["condition_rank"],
        item["display_id"],
    ))

    return ranked[:limit] if limit is not None else ranked


def _list_pants_options(
    pants: list[dict],
    size: str | int,
    desired_length: int | None,
) -> list[dict]:
    candidates: list[dict] = []
    size_text = str(size)

    for piece in pants:
        if str(piece.get("size")) != size_text:
            continue

        candidate = _describe_pants_candidate(piece, desired_length)
        if candidate is None:
            continue
        candidates.append(candidate)

    candidates.sort(key=lambda item: (
        item["priority_order"],
        item["abs_diff"],
        item["modifications_count"],
        item["condition_rank"],
        item["display_id"],
    ))
    return candidates


def _get_available_pieces_for_type(
    piece_type: str, start: _PyDate, end: _PyDate
) -> list[dict]:
    """
    Return available pieces of the given type, enriched with parent series info.
    Replace stub data with a real DB query filtered by [start, end] in production.
    """
    cache_key = (piece_type, start.isoformat(), end.isoformat())
    cached = _AVAILABILITY_CACHE.get(cache_key)
    if cached is not None:
        return [item.copy() for item in cached]

    result: list[dict] = []

    if piece_type in _COSTUME_TYPES:
        for series in _STUB_COSTUMES:
            for p in series["pieces"]:
                if p["piece_type"] == piece_type and p["status"] == "available":
                    result.append({
                        "piece_id":    p["display_id"],
                        "display_id":  p["display_id"],
                        "series_id":   series["id"],
                        "series_name": series["name"],
                        "series_type": series["type"],
                        "series_price": series["price"],
                        "size":        str(p["size"]),
                        "price":       0,
                        "piece_type":  piece_type,
                        "condition":   p.get("condition", "Good"),
                        "current_length": p.get("current_length"),
                        "modifications_count": p.get("modifications_count", 0),
                    })

    elif piece_type == "Chemise":
        for series in _STUB_CHEMISES:
            for p in series["pieces"]:
                if p["status"] == "available":
                    result.append({
                        "piece_id":    p["display_id"],
                        "display_id":  p["display_id"],
                        "series_id":   series["id"],
                        "series_name": series["name"],
                        "size":        str(p["size"]),
                        "price":       _EXTRA_PRICE["Chemise"],
                        "piece_type":  "Chemise",
                    })

    elif piece_type == "Shoes":
        for series in _STUB_CHAUSSURES:
            for p in series["pieces"]:
                if p["status"] == "available":
                    result.append({
                        "piece_id":    p["display_id"],
                        "display_id":  p["display_id"],
                        "series_id":   series["id"],
                        "series_name": series["name"],
                        "size":        str(p["size"]),
                        "price":       _EXTRA_PRICE["Shoes"],
                        "piece_type":  "Shoes",
                    })

    elif piece_type == "Accessoire":
        for acc in _STUB_ACCESSOIRES:
            for p in acc["pieces"]:
                if p["status"] == "available":
                    label = f"{acc['type']} — {acc['color']}"
                    result.append({
                        "piece_id":    p["display_id"],
                        "display_id":  p["display_id"],
                        "series_id":   acc["id"],
                        "series_name": label,
                        "size":        "—",
                        "price":       _EXTRA_PRICE["Accessoire"],
                        "piece_type":  "Accessoire",
                    })
    _AVAILABILITY_CACHE[cache_key] = [item.copy() for item in result]
    return [item.copy() for item in result]


# ─────────────────────────────────────────────────────────────────────────────
#  SHARED UI HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _section_title(text: str) -> QLabel:
    lbl = QLabel(text.upper())
    lbl.setObjectName("form_section_title")
    lbl.setFont(QFont("Poppins", 9, QFont.Weight.Bold))
    return lbl

def _divider() -> QFrame:
    f = QFrame()
    f.setObjectName("form_divider")
    f.setFrameShape(QFrame.Shape.HLine)
    f.setFixedHeight(1)
    return f

def _field_label(text: str) -> QLabel:
    lbl = QLabel(text)
    lbl.setObjectName("form_label")
    lbl.setFont(QFont("Poppins", 10, QFont.Weight.Medium))
    return lbl


def _section_header(icon: str, text: str) -> QHBoxLayout:
    row = QHBoxLayout()
    row.setSpacing(8)
    ic = QLabel()
    ic.setPixmap(qta.icon(icon, color=_PRIMARY).pixmap(14, 14))
    row.addWidget(ic)
    row.addWidget(_section_title(text))
    row.addWidget(_divider(), 1)
    return row

def _money_spin(max_val: float = 999_999) -> QDoubleSpinBox:
    sp = QDoubleSpinBox()
    sp.setRange(0, max_val)
    sp.setDecimals(0)
    sp.setSuffix("  DZD")
    sp.setSingleStep(500)
    sp.setFixedHeight(40)
    sp.setObjectName("res_form_spin")
    sp.setFont(QFont("Poppins", 10))
    return sp

def _make_combo(placeholder: str = "") -> QComboBox:
    cb = QComboBox()
    cb.setObjectName("pieces_filter_combo")
    cb.setFixedHeight(40)
    cb.setFont(QFont("Poppins", 12))
    cb.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
    cb.setMaxVisibleItems(8)
    popup = QListView()
    popup.setObjectName("pieces_combo_popup")
    popup.setFont(QFont("Poppins", 12))
    popup.setUniformItemSizes(True)
    popup.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    popup.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
    popup.setMouseTracking(True)
    popup.viewport().setMouseTracking(True)
    _apply_combo_popup_style(popup)
    cb.setView(popup)
    if placeholder:
        cb.addItem(placeholder)
        cb.model().item(0).setEnabled(False)
    return cb

def _apply_combo_popup_style(view: QListView, *, large: bool = False):
    if not large:
        view.setStyleSheet("""
            QListView#pieces_combo_popup {
                font-size: 12px;
                padding: 0px;
            }
            QListView#pieces_combo_popup::item {
                padding: 5px 10px;
                min-height: 22px;
                margin: 0px;
            }
        """)
        return
    view.setStyleSheet("""
        QListView#pieces_combo_popup {
            font-size: 12px;
            padding: 4px;
        }
        QListView#pieces_combo_popup::item {
            padding: 7px 12px;
            min-height: 24px;
            margin: 0px;
        }
    """)

def _vsep() -> QFrame:
    """Thin vertical separator between row cells."""
    f = QFrame()
    f.setFrameShape(QFrame.Shape.VLine)
    f.setStyleSheet("background: #EEF2F7; border: none; max-width: 1px;")
    return f

def _vsep_header() -> QFrame:
    f = QFrame()
    f.setFrameShape(QFrame.Shape.VLine)
    f.setStyleSheet("background: rgba(255,255,255,0.12); border: none; max-width: 1px;")
    return f


# ─────────────────────────────────────────────────────────────────────────────
#  CLIENT SELECTOR
# ─────────────────────────────────────────────────────────────────────────────

class _ClientSelector(QWidget):
    client_selected      = pyqtSignal(dict)
    client_cleared       = pyqtSignal()
    add_client_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._client: dict | None = None
        self._clients = _get_clients()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)

        self._search = QLineEdit()
        self._search.setPlaceholderText("Search by name or phone…")
        self._search.setFixedHeight(42)
        self._search.setObjectName("res_form_input")
        self._search.setFont(QFont("Poppins", 10))
        self._setup_completer()
        self._search.textChanged.connect(self._on_text_changed)
        lay.addWidget(self._search)

        self._nf_row = QWidget()
        self._nf_row.setVisible(False)
        nf = QHBoxLayout(self._nf_row)
        nf.setContentsMargins(0, 0, 0, 0)
        nf.setSpacing(8)
        nf_ic = QLabel()
        nf_ic.setPixmap(
            qta.icon("fa5s.exclamation-circle", color="#D97706").pixmap(13, 13))
        nf_lbl = QLabel("No client found")
        nf_lbl.setObjectName("res_form_not_found_lbl")
        nf_lbl.setFont(QFont("Poppins", 9))
        add_btn = Btn("Add New Client", "fa5s.user-plus", "primary", size=38)
        add_btn.clicked.connect(self.add_client_requested)
        nf.addWidget(nf_ic); nf.addWidget(nf_lbl); nf.addStretch()
        nf.addWidget(add_btn)
        lay.addWidget(self._nf_row)

        self._card = QFrame()
        self._card.setObjectName("res_form_client_card")
        self._card.setVisible(False)
        cl = QHBoxLayout(self._card)
        cl.setContentsMargins(14, 12, 14, 12)
        cl.setSpacing(12)
        c_ic = QLabel()
        c_ic.setPixmap(qta.icon("fa5s.user-circle", color="#2563EB").pixmap(24, 24))
        cl.addWidget(c_ic)
        info = QVBoxLayout(); info.setSpacing(2)
        self._card_name  = QLabel()
        self._card_name.setObjectName("res_form_card_name")
        self._card_name.setFont(QFont("Poppins", 11, QFont.Weight.Bold))
        self._card_phone = QLabel()
        self._card_phone.setObjectName("res_form_card_phone")
        self._card_phone.setFont(QFont("Poppins", 9))
        info.addWidget(self._card_name); info.addWidget(self._card_phone)
        cl.addLayout(info); cl.addStretch()
        clr = QPushButton("×")
        clr.setObjectName("res_form_card_clear")
        clr.setFixedSize(24, 24)
        clr.setCursor(Qt.CursorShape.PointingHandCursor)
        clr.setFont(QFont("Poppins", 14, QFont.Weight.Bold))
        clr.clicked.connect(self.clear)
        cl.addWidget(clr)
        lay.addWidget(self._card)

    def _setup_completer(self):
        names = [f"{c['full_name']}  ·  {c['phone']}" for c in self._clients]
        comp  = QCompleter(names)
        comp.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        comp.setFilterMode(Qt.MatchFlag.MatchContains)
        comp.activated.connect(self._on_complete)
        self._search.setCompleter(comp)

    def _on_text_changed(self, text: str):
        if not text.strip():
            self._nf_row.setVisible(False); return
        q = text.strip().lower()
        found = any(
            q in c["full_name"].lower() or q in c["phone"] for c in self._clients)
        self._nf_row.setVisible(not found)

    def _on_complete(self, text: str):
        name_part = text.split("  ·  ")[0].strip()
        for c in self._clients:
            if c["full_name"] == name_part:
                self.select_client(c)
                self._search.clear()
                return

    def select_client(self, client: dict):
        self._client = client
        self._search.setVisible(False)
        self._nf_row.setVisible(False)
        self._card_name.setText(client.get("full_name", "—"))
        self._card_phone.setText(client.get("phone", "—"))
        self._card.setVisible(True)
        self.client_selected.emit(client)

    def clear(self):
        self._client = None
        self._search.clear()
        self._card.setVisible(False)
        self._nf_row.setVisible(False)
        self._search.setVisible(True)
        self.client_cleared.emit()

    def refresh_clients(self):
        self._clients = _get_clients()
        self._setup_completer()

    def selected(self) -> dict | None:
        return self._client


# ─────────────────────────────────────────────────────────────────────────────
#  PIECE TYPE ROW  — one row per piece type in the selector table
# ─────────────────────────────────────────────────────────────────────────────

# Accent color per type  (bg, fg)
_ROW_COLORS = {
    "Jacket":     ("#EFF6FF", "#2563EB"),
    "Vest":       ("#F5F3FF", "#7C3AED"),
    "Pants":      ("#ECFDF5", "#059669"),
    "Chemise":    ("#FFF7ED", "#EA580C"),
    "Shoes":      ("#FDF2F8", "#C026D3"),
    "Accessoire": ("#F0FDF4", "#16A34A"),
}

# Fixed column widths (px) — must match header exactly
_W_TYPE   = 108
_W_SIZE   = 120
_W_SIZE_CTRL = 86
_W_SERIES = 340
_W_SERIES_CTRL = 320
_W_PRICE  = 88
_W_CLEAR  = 38


class _PieceTypeRow(QFrame):
    """
        One row: [Type label] | [Size combo] | [Series combo] | [Price] | [×]

    Cascade:
            1. User picks a size    → series combo is filtered to series with stock in that size
            2. User picks a series  → first matching piece + price is auto-resolved
      3. Clear button resets the whole row
    """
    piece_changed = pyqtSignal()
    type_changed = pyqtSignal(str)

    def __init__(
        self,
        piece_type: str | None,
        desired_length_provider=None,
        type_editable: bool = False,
        parent=None,
    ):
        super().__init__(parent)
        self._piece_type = piece_type
        self._type_editable = type_editable
        self._available: list[dict] = []
        self._available_by_type: dict[str, list[dict]] = {}
        self._selected:  dict | None = None
        self._desired_length_provider = desired_length_provider
        self._suppress_popup = False

        self.setObjectName("piece_row")
        self.setProperty("extra_row", self._type_editable)
        self.setFixedHeight(50)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        # ── Type label cell ────────────────────────────────────────────────
        type_cell = QWidget()
        type_cell.setFixedWidth(_W_TYPE)
        type_cell.setStyleSheet("background: transparent;")
        tc = QHBoxLayout(type_cell)
        tc.setContentsMargins(12, 0, 8, 0)
        tc.setSpacing(6)
        if self._type_editable:
            self._type_dot = QLabel("●")
            self._type_dot.setFixedWidth(10)
            self._type_dot.setStyleSheet("color: #CBD5E1; background: transparent; font-size: 9px;")
            tc.addWidget(self._type_dot)
            self._type_cb = _make_combo("— type —")
            self._type_cb.setFixedWidth(_W_TYPE - 26)
            self._type_cb.setMaxVisibleItems(len(_PIECE_TYPES) + 1)
            self._type_cb.view().setMinimumWidth(self._type_cb.width() + 30)
            for pt in _PIECE_TYPES:
                self._type_cb.addItem(pt, pt)
            self._type_cb.currentIndexChanged.connect(self._on_type_changed)
            tc.addWidget(self._type_cb)
            self._apply_type_style()
        else:
            bg, fg = _ROW_COLORS.get(piece_type or "", ("#F1F5F9", "#475569"))
            dot = QLabel("●")
            dot.setFixedWidth(10)
            dot.setStyleSheet(f"color: {fg}; background: transparent; font-size: 9px;")
            t_lbl = QLabel(piece_type or "—")
            t_lbl.setFont(QFont("Poppins", 10, QFont.Weight.Bold))
            t_lbl.setStyleSheet(f"color: {fg}; background: transparent;")
            tc.addWidget(dot)
            tc.addWidget(t_lbl)
        lay.addWidget(type_cell)

        lay.addWidget(_vsep())

        # ── Size combo ─────────────────────────────────────────────────────
        size_cell = QWidget()
        size_cell.setFixedWidth(_W_SIZE)
        size_cell.setStyleSheet("background: transparent;")
        size_lay = QHBoxLayout(size_cell)
        size_lay.setContentsMargins(0, 0, 0, 0)
        size_lay.setSpacing(0)
        size_lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._size_cb = _make_combo("— size —")
        self._size_cb.setFixedWidth(_W_SIZE_CTRL)
        self._size_cb.currentIndexChanged.connect(self._on_size_changed)
        size_lay.addWidget(self._size_cb)
        lay.addWidget(size_cell)

        lay.addWidget(_vsep())

        # ── Series combo ──────────────────────────────────────────────────
        series_cell = QWidget()
        series_cell.setFixedWidth(_W_SERIES)
        series_cell.setStyleSheet("background: transparent;")
        series_lay = QHBoxLayout(series_cell)
        series_lay.setContentsMargins(0, 0, 0, 0)
        series_lay.setSpacing(0)
        series_lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._series_cb = _make_combo("— series —")
        self._series_cb.setFixedWidth(_W_SERIES_CTRL)
        self._series_cb.currentIndexChanged.connect(self._on_series_changed)
        series_lay.addWidget(self._series_cb)
        lay.addWidget(series_cell)

        lay.addWidget(_vsep())

        # ── Price + clear ─────────────────────────────────────────────────
        price_cell = QWidget()
        price_cell.setFixedWidth(_W_PRICE + _W_CLEAR)
        price_cell.setStyleSheet("background: transparent;")
        p_l = QHBoxLayout(price_cell)
        p_l.setContentsMargins(4, 0, 8, 0)
        p_l.setSpacing(6)
        self._price_lbl = QLabel("—")
        self._price_lbl.setFont(QFont("Poppins", 10, QFont.Weight.Bold))
        self._price_lbl.setStyleSheet(f"color: {_PRIMARY}; background: transparent;")
        self._price_lbl.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        p_l.addWidget(self._price_lbl, 1)

        # ── Clear button ───────────────────────────────────────────────────
        self._clear_btn = QPushButton()
        self._clear_btn.setFixedSize(28, 28)
        self._clear_btn.setIcon(qta.icon("fa5s.times", color="#94A3B8"))
        self._clear_btn.setIconSize(QSize(10, 10))
        self._clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._clear_btn.setVisible(False)
        self._clear_btn.setContentsMargins(0, 0, 5, 0)
        self._clear_btn.setStyleSheet("""
            QPushButton { background: transparent; border: none; border-radius: 5px;
                          margin-right: 5px; }
            QPushButton:hover { background: #FEE2E2; }
        """)
        self._clear_btn.clicked.connect(self.clear_selection)
        p_l.addWidget(self._clear_btn, 0, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        lay.addWidget(price_cell)

        # Start disabled — enabled by load_pieces()
        self._set_enabled(False)

    # ── Enable / disable ──────────────────────────────────────────────────

    def _set_enabled(self, enabled: bool):
        self._size_cb.setEnabled(enabled)
        self._series_cb.setEnabled(False)
        # Keep row visuals driven by shared QSS so regular and extra rows stay consistent.
        self.style().unpolish(self)
        self.style().polish(self)

    # ── Cascade ───────────────────────────────────────────────────────────

    def _pants_length(self) -> int | None:
        if self.piece_type() != "Pants" or self._desired_length_provider is None:
            return None
        value = self._desired_length_provider()
        return value if value and value > 0 else None

    def _on_type_changed(self, idx: int):
        self._apply_type_style()
        if idx <= 0:
            self.load_pieces([])
            self.piece_changed.emit()
            self.type_changed.emit("")
            return
        piece_type = self.piece_type()
        self.load_pieces(self._available_by_type.get(piece_type, []))
        self.piece_changed.emit()
        self.type_changed.emit(piece_type)

    def _apply_type_style(self):
        if not self._type_editable:
            return
        piece_type = self.piece_type()
        if piece_type:
            bg, fg = _ROW_COLORS.get(piece_type, ("#F1F5F9", "#475569"))
            self._type_dot.setStyleSheet(
                f"color: {fg}; background: transparent; font-size: 9px;"
            )
            self._type_cb.setStyleSheet(
                f"QComboBox {{ background: transparent; border: none; color: {fg}; "
                "font-weight: 700; padding: 0; }"
                "QComboBox::drop-down { border: none; width: 14px; }"
                "QComboBox QAbstractItemView { color: #1E293B; }"
            )
        else:
            self._type_dot.setStyleSheet(
                "color: #CBD5E1; background: transparent; font-size: 9px;"
            )
            self._type_cb.setStyleSheet(
                "QComboBox { background: transparent; border: none; color: #94A3B8; "
                "font-weight: 700; padding: 0; }"
                "QComboBox::drop-down { border: none; width: 14px; }"
                "QComboBox QAbstractItemView { color: #1E293B; }"
            )
        self._type_cb.view().setStyleSheet("")

    def _set_series_placeholder(self, text: str):
        self._series_cb.clear()
        self._series_cb.addItem(text)
        self._series_cb.model().item(0).setEnabled(False)

    def _series_option_id(self, data) -> str | None:
        # Combo data is either:
        # 1) {"piece": {...}} for concrete piece selection rows, or
        # 2) raw `series_id` for grouped costume rows.
        if isinstance(data, dict):
            if data.get("piece"):
                return data["piece"].get("piece_id")
            return data.get("series_id")
        return data

    def _on_size_changed(self, idx: int):
        size = self._size_cb.itemData(idx)

        self._series_cb.blockSignals(True)
        self._set_series_placeholder("— series —")

        if size:
            piece_type = self.piece_type()
            if piece_type == "Pants":
                desired_length = self._pants_length()
                ranked = _list_pants_options(self._available, size, desired_length)
                for candidate in ranked:
                    diff = candidate.get("length_diff")
                    if diff is not None:
                        diff_str = f"  ({'+' if diff < 0 else '-'}{abs(diff)})" if diff != 0 else "  (✓)"
                    else:
                        diff_str = ""
                    label = (
                        f"{candidate['series_name']} · "
                        f"{candidate['current_length']}cm{diff_str}"
                    )
                    if not candidate.get("selectable", True):
                        label = f"{label}  · out of range"
                    self._series_cb.addItem(label, {"piece": candidate})
                    item = self._series_cb.model().item(self._series_cb.count() - 1)
                    if item is not None:
                        item.setEnabled(bool(candidate.get("selectable", True)))
            elif piece_type in _COSTUME_TYPES:
                matching_series: dict[str, str] = {}
                for piece in self._available:
                    if piece["size"] == size and piece["series_id"] not in matching_series:
                        matching_series[piece["series_id"]] = piece["series_name"]

                for series_id, series_name in matching_series.items():
                    count = sum(
                        1 for p in self._available
                        if p["series_id"] == series_id and p["size"] == size
                    )
                    label = f"{series_name}  ({count})" if count > 1 else series_name
                    self._series_cb.addItem(label, series_id)
            else:
                for piece in sorted(
                    (p for p in self._available if p["size"] == size),
                    key=lambda p: (p.get("series_name", ""), p.get("display_id", "")),
                ):
                    label = f"{piece['series_name']} · {piece['display_id']}"
                    self._series_cb.addItem(label, {"piece": piece})

        self._series_cb.blockSignals(False)
        self._series_cb.setEnabled(bool(size and self._series_cb.count() > 1))
        self._reset_id_price()

        if size and self._series_cb.count() > 1 and not self._suppress_popup:
            self._series_cb.setFocus()
            self._series_cb.showPopup()

        self.piece_changed.emit()

    def _find_combo_index_by_data(self, combo: QComboBox, value) -> int:
        for i in range(1, combo.count()):
            if combo.itemData(i) == value:
                return i
        return -1

    def selection_state(self) -> dict:
        return {
            "piece_type": self.piece_type(),
            "size": self._size_cb.currentData(),
            "series_option_id": self._series_option_id(self._series_cb.currentData()),
        }

    def restore_selection_state(self, state: dict):
        if not state:
            return

        target_type = state.get("piece_type")
        target_size = state.get("size")
        target_series_id = state.get("series_option_id")

        self._suppress_popup = True
        try:
            if self._type_editable:
                idx = self._find_combo_index_by_data(self._type_cb, target_type)
                if idx > 0:
                    self._type_cb.setCurrentIndex(idx)
                else:
                    return

            if target_size is None:
                return

            size_idx = self._find_combo_index_by_data(self._size_cb, target_size)
            if size_idx <= 0:
                return
            self._size_cb.setCurrentIndex(size_idx)

            if not target_series_id:
                return

            for i in range(1, self._series_cb.count()):
                if self._series_option_id(self._series_cb.itemData(i)) != target_series_id:
                    continue
                item = self._series_cb.model().item(i)
                if item is not None and not item.isEnabled():
                    return
                self._series_cb.setCurrentIndex(i)
                return
        finally:
            self._suppress_popup = False

    def _on_series_changed(self, idx: int):
        series_data = self._series_cb.currentData()
        series_id = self._series_option_id(series_data)
        size = self._size_cb.currentData()

        if not size or not series_id:
            self._reset_id_price()
            self.piece_changed.emit()
            return

        piece_type = self.piece_type()
        if piece_type == "Pants":
            selected_piece = series_data.get("piece") if isinstance(series_data, dict) else None
            matches = [selected_piece] if selected_piece else []
        elif isinstance(series_data, dict) and series_data.get("piece"):
            matches = [series_data.get("piece")]
        else:
            matches = [
                p for p in self._available
                if p["series_id"] == series_id and p["size"] == size
            ]

        if matches:
            self._selected = matches[0]
            if piece_type in _COSTUME_TYPES:
                self._price_lbl.setText("incl.")
                self._price_lbl.setStyleSheet(f"color: {_TEXT_MUTE}; background: transparent;")
            else:
                price = self._selected['price']
                self._price_lbl.setText(_money_text(price))
                self._price_lbl.setStyleSheet(f"color: {_PRIMARY}; background: transparent;")
            self._clear_btn.setVisible(True)
        else:
            self._reset_id_price()
        self.piece_changed.emit()

    def _reset_id_price(self):
        self._selected = None
        self._price_lbl.setText("—")
        self._clear_btn.setVisible(False)

    # ── Public API ─────────────────────────────────────────────────────────

    def load_pieces(self, pieces: list[dict]):
        """Populate size combo from available pieces; series is filtered later."""
        self._available = pieces
        self._set_enabled(bool(pieces))

        self._size_cb.clear()
        self._size_cb.addItem("— size —" if pieces else "— none available —")
        self._size_cb.model().item(0).setEnabled(False)

        sizes = sorted(
            {p["size"] for p in pieces},
            key=_size_sort_key,
        )
        for size in sizes:
            count = sum(1 for p in pieces if p["size"] == size)
            label = f"{size}  ({count})" if count > 1 else str(size)
            self._size_cb.addItem(label, size)

        self._series_cb.blockSignals(True)
        self._series_cb.clear()
        self._series_cb.addItem("— series —" if pieces else "— none available —")
        self._series_cb.model().item(0).setEnabled(False)
        self._series_cb.blockSignals(False)
        self._series_cb.setEnabled(False)

        self._reset_id_price()

    def refresh_matching(self):
        if self.piece_type() != "Pants":
            return

        previous_size = self._size_cb.currentData()
        previous_series_id = self._series_option_id(self._series_cb.currentData())

        if previous_size is None:
            self._set_series_placeholder("— set length —" if self._pants_length() is None else "— series —")
            self._series_cb.setEnabled(False)
            self._reset_id_price()
            self.piece_changed.emit()
            return

        self._suppress_popup = True
        self._on_size_changed(self._size_cb.currentIndex())
        self._suppress_popup = False

        if previous_series_id:
            for i in range(1, self._series_cb.count()):
                if self._series_option_id(self._series_cb.itemData(i)) == previous_series_id:
                    item = self._series_cb.model().item(i)
                    if item is not None and item.isEnabled():
                        self._series_cb.setCurrentIndex(i)
                    break

    def clear_selection(self):
        self.load_pieces(self._available)
        self.piece_changed.emit()

    def selected_piece(self) -> dict | None:
        return self._selected

    def piece_type(self) -> str:
        if self._type_editable:
            return str(self._type_cb.currentData() or "")
        return self._piece_type or ""

    def set_available_by_type(self, available_by_type: dict[str, list[dict]]):
        self._available_by_type = available_by_type
        if self._type_editable:
            self._on_type_changed(self._type_cb.currentIndex())


# ─────────────────────────────────────────────────────────────────────────────
#  PIECE SELECTOR TABLE
# ─────────────────────────────────────────────────────────────────────────────

_PIECE_TYPES = ["Jacket", "Vest", "Pants", "Chemise", "Shoes", "Accessoire"]


class _PieceSelectorTable(QWidget):
    """
    Inventory-style table  (dark header + one row per piece type).
    Header uses  #pieces_table_header / #pieces_header_cell  from style.qss.
    Rows use     #piece_row / #piece_display_id              from style.qss.
    """
    cart_updated = pyqtSignal()

    def __init__(self, pants_length_provider=None, parent=None):
        super().__init__(parent)
        self._rows: dict[str, _PieceTypeRow] = {}
        self._extra_rows: list[_PieceTypeRow] = []
        self._available_by_type: dict[str, list[dict]] = {}
        self._dates_ready = False
        self._pants_length_provider = pants_length_provider

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        lay.addWidget(self._build_header())
        lay.addWidget(_divider())

        # Locked overlay (before dates set)
        self._locked_overlay = QLabel(
            "📅   Set rental dates above to load available pieces")
        self._locked_overlay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._locked_overlay.setObjectName("pieces_empty")
        self._locked_overlay.setFont(QFont("Poppins", 10))
        self._locked_overlay.setFixedHeight(64)
        self._locked_overlay.setStyleSheet(
            "color: #94A3B8; background: #FAFBFC;")
        lay.addWidget(self._locked_overlay)

        # Row container (shown after dates set)
        self._row_container = QWidget()
        self._row_container.setObjectName("pieces_rows_container")
        self._rows_lay = QVBoxLayout(self._row_container)
        self._rows_lay.setContentsMargins(0, 0, 0, 0)
        self._rows_lay.setSpacing(0)
        for pt in _PIECE_TYPES:
            row = _PieceTypeRow(pt, desired_length_provider=self._pants_length_provider)
            row.piece_changed.connect(self.cart_updated)
            self._rows[pt] = row
            self._rows_lay.addWidget(row)

        footer = QWidget()
        footer_lay = QHBoxLayout(footer)
        footer_lay.setContentsMargins(0, 10, 0, 0)
        footer_lay.setSpacing(0)
        footer_lay.addStretch(1)
        self._add_piece_btn = btn_add_piece()
        self._add_piece_btn.setFixedHeight(34)
        self._add_piece_btn.clicked.connect(self._add_extra_row)
        self._add_piece_btn.setEnabled(False)
        footer_lay.addWidget(self._add_piece_btn)
        self._rows_lay.addWidget(footer)

        self._row_container.setVisible(False)
        lay.addWidget(self._row_container)

    # ── Dark header ────────────────────────────────────────────────────────

    def _build_header(self) -> QWidget:
        hdr = QWidget()
        hdr.setObjectName("pieces_table_header")
        hdr.setFixedHeight(36)
        lay = QHBoxLayout(hdr)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        def _hc(text: str, fixed: int = 0, align=Qt.AlignmentFlag.AlignLeft,
                l_pad: int = 12, r_pad: int = 0) -> QLabel:
            lbl = QLabel(text.upper())
            lbl.setObjectName("pieces_header_cell")
            lbl.setFont(QFont("Poppins", 9, QFont.Weight.Bold))
            lbl.setAlignment(align | Qt.AlignmentFlag.AlignVCenter)
            if fixed:
                lbl.setFixedWidth(fixed)
            lbl.setContentsMargins(l_pad, 0, r_pad, 0)
            return lbl

        lay.addWidget(_hc("Type",      fixed=_W_TYPE))
        lay.addWidget(_vsep_header())
        lay.addWidget(_hc("Size",      fixed=_W_SIZE,  l_pad=8))
        lay.addWidget(_vsep_header())
        lay.addWidget(_hc("Series / Name", fixed=_W_SERIES, l_pad=10))
        lay.addWidget(_vsep_header())
        lay.addWidget(_hc("Price",     fixed=_W_PRICE + _W_CLEAR,
                          align=Qt.AlignmentFlag.AlignRight, r_pad=12))
        return hdr

    # ── Public API ─────────────────────────────────────────────────────────

    def set_dates(self, start: QDate, end: QDate):
        self._locked_overlay.setVisible(False)
        self._row_container.setVisible(True)
        self._dates_ready = True
        self._add_piece_btn.setEnabled(True)
        selection_state = {pt: row.selection_state() for pt, row in self._rows.items()}
        extra_selection_state = [row.selection_state() for row in self._extra_rows]
        self._available_by_type = {}
        for pt, row in self._rows.items():
            pieces = _get_available_pieces_for_type(
                pt, start.toPyDate(), end.toPyDate())
            self._available_by_type[pt] = pieces
            row.load_pieces(pieces)
            row.restore_selection_state(selection_state.get(pt, {}))
        for row in self._extra_rows:
            row.set_available_by_type(self._available_by_type)
        for row, state in zip(self._extra_rows, extra_selection_state):
            row.restore_selection_state(state)
        self.cart_updated.emit()

    def clear(self):
        self._row_container.setVisible(False)
        self._locked_overlay.setVisible(True)
        self._dates_ready = False
        self._add_piece_btn.setEnabled(False)
        for row in self._rows.values():
            row.clear_selection()
        for row in self._extra_rows:
            row.setParent(None)
            row.deleteLater()
        self._extra_rows.clear()

    def refresh_pants_matching(self):
        for row in list(self._rows.values()) + self._extra_rows:
            if row.piece_type() == "Pants":
                row.refresh_matching()
        self.cart_updated.emit()

    def get_pieces(self) -> list[dict]:
        all_rows = list(self._rows.values()) + self._extra_rows
        return [r.selected_piece() for r in all_rows
                if r.selected_piece() is not None]

    def get_subtotal(self) -> float:
        return self._calculate_total()

    def _calculate_total(self) -> float:
        pieces = self.get_pieces()
        total = 0.0
        # Costume: charge ONE series price for all costume pieces
        primary = self._get_primary_costume_series()
        if primary is not None:
            total += primary["series_price"]
        # Extras
        for p in pieces:
            if p["piece_type"] not in _COSTUME_TYPES:
                total += p["price"]
        return total

    def _get_primary_costume_series(self) -> dict | None:
        """Return the primary costume piece whose series sets the price.

        Priority: Vest > Jacket > Pants.  If the client mixes pieces
        from different series the price comes from the highest-priority
        piece's series (typically the Vest).
        """
        _PRIORITY = {"Vest": 0, "Jacket": 1, "Pants": 2}
        best: dict | None = None
        best_pri = 99
        for p in self.get_pieces():
            if p["piece_type"] in _COSTUME_TYPES:
                pri = _PRIORITY.get(p["piece_type"], 99)
                if pri < best_pri:
                    best = p
                    best_pri = pri
        return best

    def get_costume_series_map(self) -> dict[str, dict]:
        """Group selected costume pieces by series, returning series info.

        Only the *primary* series carries the price; others are marked
        with ``is_primary = False`` so the summary can show 'incl.'.
        """
        primary = self._get_primary_costume_series()
        primary_sid = primary.get("series_id", "") if primary else ""

        series_map: dict[str, dict] = {}
        for p in self.get_pieces():
            if p["piece_type"] not in _COSTUME_TYPES:
                continue
            sid = p.get("series_id", "")
            if sid not in series_map:
                series_map[sid] = {
                    "series_name": p.get("series_name", sid),
                    "series_type": p.get("series_type", ""),
                    "series_price": p.get("series_price", 0),
                    "is_primary": sid == primary_sid,
                    "pieces": [],
                }
            series_map[sid]["pieces"].append(p)
        return series_map

    def _add_extra_row(self):
        if not self._dates_ready:
            return
        row = _PieceTypeRow(
            None,
            desired_length_provider=self._pants_length_provider,
            type_editable=True,
        )
        row.set_available_by_type(self._available_by_type)
        row.piece_changed.connect(self.cart_updated)
        row.type_changed.connect(lambda _t, r=row: self._reposition_extra_row(r))
        self._extra_rows.append(row)
        insert_at = max(0, self._rows_lay.count() - 1)
        self._rows_lay.insertWidget(insert_at, row)
        self.cart_updated.emit()

    def _reposition_extra_row(self, row: _PieceTypeRow):
        piece_type = row.piece_type()
        if piece_type not in _PIECE_TYPES:
            return
        base_row = self._rows.get(piece_type)
        if base_row is None:
            return

        base_index = self._rows_lay.indexOf(base_row)
        current_index = self._rows_lay.indexOf(row)
        if base_index < 0 or current_index < 0:
            return

        footer_index = self._rows_lay.count() - 1
        target_index = base_index + 1
        for i in range(base_index + 1, footer_index):
            w = self._rows_lay.itemAt(i).widget()
            if w is None or w is row:
                continue
            if isinstance(w, _PieceTypeRow) and w not in self._rows.values():
                if w.piece_type() == piece_type:
                    target_index = i + 1

        if current_index != target_index:
            self._rows_lay.removeWidget(row)
            if current_index < target_index:
                target_index -= 1
            self._rows_lay.insertWidget(target_index, row)
            self._sync_extra_rows_order()

    def _sync_extra_rows_order(self):
        ordered: list[_PieceTypeRow] = []
        for i in range(self._rows_lay.count()):
            w = self._rows_lay.itemAt(i).widget()
            if isinstance(w, _PieceTypeRow) and w not in self._rows.values():
                ordered.append(w)
        self._extra_rows = ordered


# ─────────────────────────────────────────────────────────────────────────────
#  PAYMENT METHOD TOGGLE
# ─────────────────────────────────────────────────────────────────────────────

class _MethodToggle(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        for i, (text, val) in enumerate(
            [("💵  Cash", "cash"), ("📱  Mobile", "mobile")]
        ):
            btn = QPushButton(text)
            btn.setCheckable(True)
            btn.setProperty("_val", val)
            btn.setObjectName("res_form_method_btn")
            btn.setFixedHeight(40)
            btn.setFont(QFont("Poppins", 10, QFont.Weight.Bold))
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            self._group.addButton(btn, i)
            lay.addWidget(btn)
        self._group.button(0).setChecked(True)

    def value(self) -> str:
        btn = self._group.checkedButton()
        return btn.property("_val") if btn else "cash"


class _DirectLengthSpin(QSpinBox):
    """Spinbox that clears placeholder-like text on focus for direct typing."""

    def _prepare_direct_input(self):
        editor = self.lineEdit()
        if not editor:
            return
        if self.value() == self.minimum():
            editor.clear()
        else:
            editor.selectAll()

    def focusInEvent(self, event):
        super().focusInEvent(event)
        self._prepare_direct_input()

    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        self._prepare_direct_input()


# ─────────────────────────────────────────────────────────────────────────────
#  MAIN FORM VIEW
# ─────────────────────────────────────────────────────────────────────────────

class ReservationFormView(QWidget):
    """
    New-reservation form — v5.

    Signals:
        saved(dict)            — validated payload
        go_back()              — back navigation requested
        request_add_client()   — open add-client flow
    """
    saved              = pyqtSignal(dict)
    go_back            = pyqtSignal()
    request_add_client = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("view_content")
        self._build_ui()

    # ── Root layout ───────────────────────────────────────────────────────

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_header())

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setObjectName("form_scroll")

        body = QWidget()
        body.setObjectName("form_body")
        bl = QHBoxLayout(body)
        bl.setContentsMargins(28, 28, 28, 28)
        bl.setSpacing(24)
        bl.setAlignment(Qt.AlignmentFlag.AlignTop)
        bl.addLayout(self._build_left_col(), 65)
        bl.addLayout(self._build_right_col(), 35)
        self._recalculate_total()

        scroll.setWidget(body)
        root.addWidget(scroll, 1)
        root.addWidget(self._build_footer())

    # ── Header bar ────────────────────────────────────────────────────────

    def _build_header(self) -> QWidget:
        bar = QFrame()
        bar.setObjectName("res_form_header")
        bar.setFixedHeight(56)
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(20, 0, 24, 0)
        lay.setSpacing(12)

        back = QPushButton()
        back.setObjectName("res_det_back_btn")
        back.setIcon(qta.icon("fa5s.arrow-left", color=_PRIMARY))
        back.setIconSize(QSize(14, 14))
        back.setFixedSize(36, 36)
        back.setCursor(Qt.CursorShape.PointingHandCursor)
        back.clicked.connect(self.go_back)
        lay.addWidget(back)

        sep = QFrame()
        sep.setObjectName("res_det_vline")
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setFixedWidth(1)
        lay.addWidget(sep)

        ic = QLabel()
        ic.setPixmap(qta.icon("fa5s.calendar-plus", color=_PRIMARY).pixmap(16, 16))
        lay.addWidget(ic)

        title = QLabel("New Reservation")
        title.setObjectName("page_title")
        title.setFont(QFont("Poppins", 13, QFont.Weight.Bold))
        lay.addWidget(title)
        lay.addStretch()
        return bar

    # ── Left column ───────────────────────────────────────────────────────

    def _build_left_col(self) -> QVBoxLayout:
        col = QVBoxLayout()
        col.setSpacing(20)
        col.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Error banner
        self._error_lbl = QLabel()
        self._error_lbl.setObjectName("res_form_error")
        self._error_lbl.setVisible(False)
        self._error_lbl.setWordWrap(True)
        self._error_lbl.setFont(QFont("Poppins", 10))
        col.addWidget(self._error_lbl)

        # ── 1. Rental Dates ───────────────────────────────────────
        col.addLayout(_section_header("fa5s.calendar-alt", "1. Rental Dates"))

        date_card = QFrame()
        date_card.setObjectName("form_card")
        dc = QHBoxLayout(date_card)
        dc.setContentsMargins(16, 16, 16, 16)
        dc.setSpacing(16)

        today = QDate.currentDate()
        self._date_range = DateRangeSelector("", self)
        self._date_range.setFixedWidth(340)
        self._date_range.set_range(today, today.addDays(2))
        self._date_range.range_changed.connect(self._on_dates_changed)

        self._duration_lbl = QLabel()
        self._duration_lbl.setFont(QFont("Poppins", 9, QFont.Weight.Bold))
        self._duration_lbl.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        self._duration_lbl.setStyleSheet("""
            background: #EFF6FF; color: #1D4ED8;
            border: 1.5px solid #BFDBFE; border-radius: 8px;
            padding: 6px 12px; font-size: 11px;
        """)

        dc.addWidget(self._date_range, 0)
        dc.addWidget(self._duration_lbl)
        dc.addStretch(1)

        col.addWidget(date_card)
        self._on_dates_changed()   # init duration label

        # ── 2. Pieces ─────────────────────────────────────────────
        col.addLayout(_section_header("fa5s.tshirt", "2. Pieces"))

        piece_card = QFrame()
        piece_card.setObjectName("form_card")
        pc = QVBoxLayout(piece_card)
        pc.setContentsMargins(0, 0, 0, 0)
        pc.setSpacing(0)

        # Info hint strip
        hint = QWidget()
        hint.setStyleSheet("background: #F8FAFC;")
        h_lay = QHBoxLayout(hint)
        h_lay.setContentsMargins(14, 7, 14, 7)
        h_ic = QLabel()
        h_ic.setPixmap(qta.icon("fa5s.info-circle", color="#94A3B8").pixmap(12, 12))
        h_ic.setStyleSheet("background: transparent;")
        h_lbl = QLabel(
            "All rows are optional. Pick only the pieces the client needs. "
            "The first available unit matching the chosen series + size is assigned.")
        h_lbl.setFont(QFont("Poppins", 9))
        h_lbl.setStyleSheet("color: #94A3B8; background: transparent;")
        h_lbl.setWordWrap(True)
        h_lay.addWidget(h_ic); h_lay.addSpacing(4); h_lay.addWidget(h_lbl, 1)
        pc.addWidget(hint)

        pants_bar = QWidget()
        pants_bar.setStyleSheet("background: #FFFFFF;")
        pants_lay = QHBoxLayout(pants_bar)
        pants_lay.setContentsMargins(14, 10, 14, 10)
        pants_lay.setSpacing(10)

        pants_ic = QLabel()
        pants_ic.setPixmap(qta.icon("fa5s.ruler-vertical", color="#F57C00").pixmap(12, 12))
        pants_ic.setStyleSheet("background: transparent;")
        pants_lay.addWidget(pants_ic)

        pants_lbl = QLabel("Client pants length (cm)")
        pants_lbl.setFont(QFont("Poppins", 9, QFont.Weight.Medium))
        pants_lbl.setStyleSheet("color: #6C757D; background: transparent;")
        pants_lay.addWidget(pants_lbl)

        self._pants_length_spin = _DirectLengthSpin()
        self._pants_length_spin.setObjectName("res_form_spin")
        self._pants_length_spin.setRange(0, 130)
        self._pants_length_spin.setSpecialValueText("Not set")
        self._pants_length_spin.setValue(0)
        self._pants_length_spin.setFixedHeight(32)
        self._pants_length_spin.setFixedWidth(110)
        self._pants_length_spin.setFont(QFont("Poppins", 10))
        self._pants_length_spin.valueChanged.connect(self._on_pants_length_changed)
        pants_lay.addWidget(self._pants_length_spin)

        pants_hint = QLabel("Used to rank pants with the smallest alteration first")
        pants_hint.setFont(QFont("Poppins", 9))
        pants_hint.setStyleSheet("color: #94A3B8; background: transparent;")
        pants_lay.addWidget(pants_hint)
        pants_lay.addStretch()

        pc.addWidget(pants_bar)
        pc.addWidget(_divider())

        self._piece_sel = _PieceSelectorTable(self._pants_length_value)
        self._piece_sel.cart_updated.connect(self._recalculate_total)
        pc.addWidget(self._piece_sel)

        col.addWidget(piece_card)
        # Unlock with current dates
        start, end = self._date_range.get_range()
        if start and end:
            self._piece_sel.set_dates(start, end)

        # ── 3. Client ─────────────────────────────────────────────
        col.addLayout(_section_header("fa5s.user", "3. Client"))
        self._client_sel = _ClientSelector()
        self._client_sel.add_client_requested.connect(self._on_add_client_requested)

        client_card = QFrame()
        client_card.setObjectName("form_card")
        cc = QVBoxLayout(client_card)
        cc.setContentsMargins(16, 16, 16, 16)
        cc.addWidget(self._client_sel)
        col.addWidget(client_card)

        return col

    # ── Right column ──────────────────────────────────────────────────────

    def _build_right_col(self) -> QVBoxLayout:
        col = QVBoxLayout()
        col.setSpacing(20)
        col.setAlignment(Qt.AlignmentFlag.AlignTop)

        col.addLayout(_section_header("fa5s.file-invoice-dollar", "Summary"))
        col.addWidget(self._build_payment_card())

        col.addLayout(_section_header("fa5s.sticky-note", "Notes"))
        self._notes = QTextEdit()
        self._notes.setObjectName("res_form_notes")
        self._notes.setPlaceholderText("Optional notes about this reservation…")
        self._notes.setFixedHeight(110)
        self._notes.setFont(QFont("Poppins", 10))
        col.addWidget(self._notes)
        return col

    def _build_payment_card(self) -> QWidget:
        card = QFrame()
        card.setObjectName("form_card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(14)

        # Selected pieces mini-list
        self._summary_list = QWidget()
        self._summary_list.setStyleSheet("background: transparent;")
        self._summary_vlay = QVBoxLayout(self._summary_list)
        self._summary_vlay.setContentsMargins(0, 0, 0, 0)
        self._summary_vlay.setSpacing(3)
        self._summary_empty = QLabel("No pieces selected yet")
        self._summary_empty.setFont(QFont("Poppins", 9))
        self._summary_empty.setStyleSheet("color: #CBD5E1; background: transparent;")
        self._summary_vlay.addWidget(self._summary_empty)
        lay.addWidget(self._summary_list)

        lay.addWidget(_divider())

        # Subtotal
        sub_row = QHBoxLayout(); sub_row.setSpacing(6)
        sub_l = QLabel("Subtotal")
        sub_l.setFont(QFont("Poppins", 9))
        sub_l.setStyleSheet(f"color: {_TEXT_MUTE};")
        sub_row.addWidget(sub_l); sub_row.addStretch()
        self._subtotal_lbl = QLabel("0 DZD")
        self._subtotal_lbl.setFont(QFont("Poppins", 15, QFont.Weight.Bold))
        self._subtotal_lbl.setStyleSheet(f"color: {_PRIMARY};")
        sub_row.addWidget(self._subtotal_lbl)
        lay.addLayout(sub_row)

        lay.addWidget(_divider())

        lay.addWidget(_field_label("Final Total Price"))
        self._total_spin = _money_spin()
        self._total_spin.valueChanged.connect(self._on_payment_changed)
        lay.addWidget(self._total_spin)

        lay.addWidget(_field_label("Initial Deposit  (optional)"))
        self._deposit_spin = _money_spin()
        self._deposit_spin.valueChanged.connect(self._on_payment_changed)
        lay.addWidget(self._deposit_spin)

        self._remaining_lbl = QLabel("Remaining: 0 DZD")
        self._remaining_lbl.setObjectName("res_form_remaining")
        self._remaining_lbl.setFont(QFont("Poppins", 10, QFont.Weight.Bold))
        lay.addWidget(self._remaining_lbl)

        lay.addWidget(_divider())
        lay.addWidget(_field_label("Payment method"))
        self._method_toggle = _MethodToggle()
        lay.addWidget(self._method_toggle)
        return card

    # ── Footer ────────────────────────────────────────────────────────────

    def _build_footer(self) -> QWidget:
        footer = QFrame()
        footer.setObjectName("res_form_footer")
        footer.setFixedHeight(64)
        lay = QHBoxLayout(footer)
        lay.setContentsMargins(24, 0, 24, 0)
        lay.setSpacing(10)
        lay.addStretch()
        cancel_btn = Btn("Cancel",           "",            "secondary", size=40)
        save_btn   = Btn("Save Reservation", "fa5s.check",  "primary",   size=40)
        cancel_btn.clicked.connect(self.go_back)
        save_btn.clicked.connect(self._save)
        lay.addWidget(cancel_btn)
        lay.addWidget(save_btn)
        return footer

    # ── Reactive updates ──────────────────────────────────────────────────

    def _on_dates_changed(self):
        start, end = self._date_range.get_range()
        if not start or not end:
            self._duration_lbl.setText("⏱  Select dates")
            return
        if end < start:
            end = start
            self._date_range.set_range(start, end)
        days = start.daysTo(end)
        self._duration_lbl.setText(f"⏱  {days} day{'s' if days != 1 else ''}")
        if hasattr(self, "_piece_sel"):
            self._piece_sel.set_dates(start, end)

    def _pants_length_value(self) -> int | None:
        if not hasattr(self, "_pants_length_spin"):
            return None
        value = self._pants_length_spin.value()
        return value if value > 0 else None

    def _on_pants_length_changed(self, _value: int):
        if hasattr(self, "_piece_sel"):
            self._piece_sel.refresh_pants_matching()

    def _recalculate_total(self):
        if not hasattr(self, "_summary_vlay") or not hasattr(self, "_total_spin"):
            return

        pieces    = self._piece_sel.get_pieces()
        total_sum = self._piece_sel.get_subtotal()

        # Rebuild summary list
        while self._summary_vlay.count():
            item = self._summary_vlay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not pieces:
            lbl = QLabel("No pieces selected yet")
            lbl.setFont(QFont("Poppins", 9))
            lbl.setStyleSheet("color: #CBD5E1; background: transparent;")
            self._summary_vlay.addWidget(lbl)
        else:
            # ── Costume series (grouped) ──
            series_map = self._piece_sel.get_costume_series_map()
            for sid, info in series_map.items():
                type_names = ", ".join(p["piece_type"] for p in info["pieces"])
                is_primary = info.get("is_primary", False)
                rw = QWidget(); rw.setStyleSheet("background:transparent;")
                rl = QHBoxLayout(rw)
                rl.setContentsMargins(0, 1, 0, 1); rl.setSpacing(6)
                dot = QLabel("●")
                dot.setFixedWidth(10)
                dot.setStyleSheet("color:#2563EB; background:transparent; font-size:9px;")
                t_l = QLabel(info["series_name"])
                t_l.setFont(QFont("Poppins", 9, QFont.Weight.Bold))
                t_l.setStyleSheet(f"color:{_PRIMARY}; background:transparent;")
                desc_l = QLabel(f"({type_names})")
                desc_l.setFont(QFont("Poppins", 8))
                desc_l.setStyleSheet(f"color:{_TEXT_MUTE}; background:transparent;")
                if is_primary:
                    pr_l = QLabel(_money_text(info["series_price"]))
                    pr_l.setStyleSheet(f"color:{_PRIMARY}; background:transparent;")
                else:
                    pr_l = QLabel("incl.")
                    pr_l.setStyleSheet(f"color:{_TEXT_MUTE}; background:transparent;")
                pr_l.setFont(QFont("Poppins", 9, QFont.Weight.Bold))
                pr_l.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                rl.addWidget(dot); rl.addWidget(t_l); rl.addWidget(desc_l, 1)
                rl.addWidget(pr_l)
                self._summary_vlay.addWidget(rw)

            # ── Extras (Chemise, Shoes, Accessoire) ──
            for p in pieces:
                if p["piece_type"] in _COSTUME_TYPES:
                    continue
                _, fg = _ROW_COLORS.get(p["piece_type"], ("#F1F5F9", "#475569"))
                rw = QWidget(); rw.setStyleSheet("background:transparent;")
                rl = QHBoxLayout(rw)
                rl.setContentsMargins(0, 1, 0, 1); rl.setSpacing(6)
                dot = QLabel("●")
                dot.setFixedWidth(10)
                dot.setStyleSheet(f"color:{fg}; background:transparent; font-size:9px;")
                t_l = QLabel(p["piece_type"])
                t_l.setFont(QFont("Poppins", 9))
                t_l.setStyleSheet(f"color:{_TEXT_MUTE}; background:transparent;")
                t_l.setFixedWidth(70)
                id_l = QLabel(p.get("series_name", p["display_id"]))
                id_l.setFont(QFont("Poppins", 9))
                id_l.setStyleSheet(f"color:{_PRIMARY}; background:transparent;")
                price = p['price']
                pr_l = QLabel(_money_text(price))
                pr_l.setFont(QFont("Poppins", 9, QFont.Weight.Bold))
                pr_l.setStyleSheet(f"color:{_PRIMARY if price > 0 else _TEXT_MUTE}; background:transparent;")
                pr_l.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                rl.addWidget(dot); rl.addWidget(t_l)
                rl.addWidget(id_l, 1); rl.addWidget(pr_l)
                self._summary_vlay.addWidget(rw)

        self._subtotal_lbl.setText(_money_text(total_sum, free_text="0 DZD"))
        self._total_spin.blockSignals(True)
        self._total_spin.setValue(total_sum)
        self._total_spin.blockSignals(False)
        self._on_payment_changed()

    def _on_payment_changed(self):
        total   = self._total_spin.value()
        deposit = self._deposit_spin.value()
        rem     = total - deposit
        self._remaining_lbl.setText(
            f"Remaining: {_money_text(max(0, rem), free_text='0 DZD')}"
        )
        self._remaining_lbl.setProperty("error", rem < 0)
        self._remaining_lbl.style().unpolish(self._remaining_lbl)
        self._remaining_lbl.style().polish(self._remaining_lbl)

    # ── Validation & save ─────────────────────────────────────────────────

    def _show_error(self, msg: str):
        self._error_lbl.setText(f"⚠  {msg}")
        self._error_lbl.setVisible(True)

    def _on_add_client_requested(self):
        from ui.views.clients.client_form_dialog import ClientFormDialog
        dlg = ClientFormDialog(parent=self)
        dlg.saved.connect(self._on_client_saved_from_dialog)
        dlg.exec()

    def _on_client_saved_from_dialog(self, data: dict):
        max_id = max((c.get("id", 0) for c in _STUB_CLIENTS), default=0)
        new_client = {
            "id": data.get("id") or (max_id + 1),
            "full_name": data.get("full_name", "").strip(),
            "phone": data.get("phone", "").strip(),
        }
        for existing in _get_clients():
            if (
                existing.get("full_name", "").casefold() == new_client["full_name"].casefold()
                and existing.get("phone", "") == new_client["phone"]
            ):
                self._client_sel.refresh_clients()
                self._client_sel.select_client(existing)
                return
        _STUB_CLIENTS.append(new_client)
        self._client_sel.refresh_clients()
        self._client_sel.select_client(new_client)

    def _save(self):
        self._error_lbl.setVisible(False)

        client = self._client_sel.selected()
        if not client:
            self._show_error("Please select a client before saving.")
            return

        start, end = self._date_range.get_range()
        if not start or not end or end <= start:
            self._show_error("Please select a valid date range.")
            return

        pieces = self._piece_sel.get_pieces()
        if not pieces:
            self._show_error("Please select at least one piece.")
            return

        total   = float(self._total_spin.value())
        deposit = float(self._deposit_spin.value())
        if total <= 0:
            self._show_error("Total price must be greater than 0.")
            return
        if deposit > total:
            self._show_error("Deposit cannot exceed the total price.")
            return

        self.saved.emit({
            "client_id":      client["id"],
            "client_name":    client["full_name"],
            "client_phone":   client.get("phone", "—"),
            "start_date":     start.toPyDate(),
            "end_date":       end.toPyDate(),
            "desired_pants_length": self._pants_length_value(),
            "piece_ids":      [p["piece_id"] for p in pieces],
            "pieces":         pieces,
            "total_price":    total,
            "deposit":        deposit,
            "payment_method": self._method_toggle.value(),
            "notes":          self._notes.toPlainText().strip(),
        })

    # ── Public API ────────────────────────────────────────────────────────

    def reset(self):
        self._client_sel.clear()
        today = QDate.currentDate()
        self._date_range.set_range(today, today.addDays(2))
        self._piece_sel.clear()
        self._piece_sel.set_dates(today, today.addDays(2))
        self._pants_length_spin.setValue(0)
        self._total_spin.setValue(0)
        self._deposit_spin.setValue(0)
        self._subtotal_lbl.setText("0 DZD")
        self._notes.clear()
        self._error_lbl.setVisible(False)

    def refresh_clients(self):
        self._client_sel.refresh_clients()
