"""
inventory_view.py  (wired with form dialogs)
Only the _show_add_menu and new signal handlers changed.
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QButtonGroup, QPushButton, QMenu,
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QCursor
import qtawesome as qta

from ui.widgets.action_buttons import Btn, SeriesActions
from ui.widgets.data_table import DataTable, AvailabilityBadge, StatsBar
from ui.widgets.confirmation_dialog import confirm_delete

# ── NEW: import form dialogs ────────────────────────────────────────────────
from ui.views.inventory.inventory_forms import (
    SeriesFormDialog,
    ChemiseFormDialog,
    ChaussureFormDialog,
    AccessoireFormDialog,
)


# ── Category tab bar ───────────────────────────────────────────────────────

class _CategoryTab(QPushButton):
    def __init__(self, label, count, icon_name, parent=None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self._label = label
        self._count = count
        self._update_text()
        self.setFixedHeight(36)
        self.setStyleSheet("""
            QPushButton {
                background: transparent; color: #6C757D;
                border: none; border-bottom: 3px solid transparent;
                border-radius: 0px; font-size: 13px; font-weight: 500; padding: 0 16px;
            }
            QPushButton:checked { color: #1C2C55; border-bottom: 3px solid #1C2C55; font-weight: 700; }
            QPushButton:hover:!checked { color: #343A40; background: #F8F9FA; }
        """)

    def _update_text(self):
        self.setText(f"  {self._label}  {self._count}")
        self.setFont(QFont("Segoe UI", 12))

    def set_count(self, count):
        self._count = count
        self._update_text()


# ── Main View ──────────────────────────────────────────────────────────────

class InventoryView(QWidget):
    add_costume_series  = pyqtSignal()
    add_chemise         = pyqtSignal()
    add_chaussure       = pyqtSignal()
    add_accessoire      = pyqtSignal()
    open_series_details = pyqtSignal(str)
    edit_series         = pyqtSignal(str)
    delete_series       = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("view_content")
        self._active_tab = "all"
        self._search_text = ""
        self._build_ui()
        self._load_sample_data()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 24)
        root.setSpacing(0)
        root.addWidget(self._build_header())
        root.addSpacing(12)
        root.addWidget(self._build_tab_bar())
        root.addWidget(self._build_divider())
        root.addSpacing(10)
        root.addWidget(self._build_stats_bar())
        root.addSpacing(12)
        self._table = DataTable()
        root.addWidget(self._table, 1)

    def _build_header(self):
        w = QWidget(); w.setStyleSheet("background: transparent;")
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0); lay.setSpacing(12)
        title = QLabel("Inventory")
        title.setObjectName("view_title")
        title.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        title.setStyleSheet("color: #212529;")
        lay.addWidget(title); lay.addStretch()
        self._add_btn = Btn("Add New", "fa5s.plus", "primary", size=40)
        self._add_btn.clicked.connect(self._show_add_menu)
        lay.addWidget(self._add_btn)
        return w

    def _build_tab_bar(self):
        w = QWidget(); w.setStyleSheet("background: transparent;")
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0); lay.setSpacing(0)
        self._tab_group = QButtonGroup(self)
        self._tab_group.setExclusive(True)
        self._tabs = {}
        for key, label, count, icon in [
            ("all",         "All",         0, "fa5s.th-list"),
            ("costumes",    "Costumes",    0, "fa5s.tshirt"),
            ("chemises",    "Chemises",    0, "fa5s.tshirt"),
            ("chaussures",  "Chaussures",  0, "fa5s.shoe-prints"),
            ("accessoires", "Accessoires", 0, "fa5s.star"),
        ]:
            btn = _CategoryTab(label, count, icon)
            btn.clicked.connect(lambda checked, k=key: self._on_tab(k))
            self._tab_group.addButton(btn)
            self._tabs[key] = btn
            lay.addWidget(btn)
        self._tabs["all"].setChecked(True)
        lay.addStretch()
        return w

    def _build_divider(self):
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFixedHeight(1)
        line.setStyleSheet("background: #DEE2E6; border: none;")
        return line

    def _build_stats_bar(self):
        self._stats = StatsBar()
        self._stats.add_stat("available", "#28A745", "Available")
        self._stats.add_stat("rented",    "#DC3545", "Rented")
        self._stats.add_stat("cleaning",  "#9C27B0", "Cleaning")
        self._stats.add_stat("damaged",   "#495057", "Damaged")
        return self._stats

    # ── Add menu — opens the correct dialog ────────────────────

    def _show_add_menu(self):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background: white; border: 1px solid #DEE2E6;
                border-radius: 8px; padding: 4px;
            }
            QMenu::item {
                padding: 10px 20px; font-size: 13px;
                color: #212529; border-radius: 4px;
            }
            QMenu::item:selected { background: #EEF2FF; color: #1C2C55; }
        """)
        menu.addAction(qta.icon("fa5s.tshirt"),      "Costume Series",
                       self._open_series_form)
        menu.addAction(qta.icon("fa5s.tshirt"),      "Chemise",
                       self._open_chemise_form)
        menu.addAction(qta.icon("fa5s.shoe-prints"), "Chaussures",
                       self._open_chaussure_form)
        menu.addAction(qta.icon("fa5s.star"),        "Accessoire",
                       self._open_accessoire_form)
        menu.exec(self._add_btn.mapToGlobal(self._add_btn.rect().bottomLeft()))

    # ── Dialog launchers ────────────────────────────────────────

    def _open_series_form(self):
        dlg = SeriesFormDialog(parent=self)
        dlg.saved.connect(self._on_series_saved)
        dlg.exec()

    def _open_chemise_form(self):
        dlg = ChemiseFormDialog(parent=self)
        dlg.saved.connect(self._on_chemise_saved)
        dlg.exec()

    def _open_chaussure_form(self):
        dlg = ChaussureFormDialog(parent=self)
        dlg.saved.connect(self._on_chaussure_saved)
        dlg.exec()

    def _open_accessoire_form(self):
        dlg = AccessoireFormDialog(parent=self)
        dlg.saved.connect(self._on_accessoire_saved)
        dlg.exec()

    # ── Save handlers — append to local data + refresh ─────────

    def _on_series_saved(self, data: dict):
        # TODO: send to backend API, get real ID back
        new_id = f"s{len(self._costumes) + 1}"
        sizes_str = "→".join(str(s) for s in data["sizes"][:1] + data["sizes"][-1:]) \
                    if len(data["sizes"]) > 1 else str(data["sizes"][0])
        self._costumes.append({
            "id":        new_id,
            "name":      data["series_name"],
            "type":      data["costume_type"],
            "color":     data["color"],
            "sizes":     sizes_str,
            "total":     len(data["sizes"]) * (2 if data["costume_type"] == "2-piece" else 3),
            "available": len(data["sizes"]) * (2 if data["costume_type"] == "2-piece" else 3),
        })
        self.refresh()

    def _on_chemise_saved(self, data: dict):
        new_id = f"ch{len(self._chemises) + 1}"
        total = sum(data["sizes"].values())
        self._chemises.append({
            "id":        new_id,
            "name":      data["name"],
            "color":     data["color"],
            "sizes":     " ".join(data["sizes"].keys()),
            "total":     total,
            "available": total,
        })
        self.refresh()

    def _on_chaussure_saved(self, data: dict):
        new_id = f"sh{len(self._chaussures) + 1}"
        total = sum(data["sizes"].values())
        self._chaussures.append({
            "id":        new_id,
            "name":      data["name"],
            "color":     data["color"],
            "sizes":     " ".join(str(s) for s in data["sizes"].keys()),
            "total":     total,
            "available": total,
        })
        self.refresh()

    def _on_accessoire_saved(self, data: dict):
        new_id = f"ac{len(self._accessoires) + 1}"
        self._accessoires.append({
            "id":        new_id,
            "type":      data["type"],
            "color":     data["color"],
            "total":     data["quantity"],
            "available": data["quantity"],
        })
        self.refresh()

    # ── Tab / search ────────────────────────────────────────────

    def _on_tab(self, key):
        self._active_tab = key
        self._refresh_table()

    def _on_search(self, text):
        self._search_text = text.lower().strip()
        self._refresh_table()

    # ── Sample data ─────────────────────────────────────────────

    def _load_sample_data(self):
        self._costumes = [
            {"id": "s15", "name": "Classic Navy Blue", "type": "3-piece",
             "color": "Navy Blue", "sizes": "46→58", "total": 18, "available": 12},
            {"id": "s7",  "name": "Luxury Black Eve",  "type": "3-piece",
             "color": "Black",     "sizes": "44→56", "total": 15, "available": 10},
            {"id": "s3",  "name": "Modern Gray",       "type": "2-piece",
             "color": "Gray",      "sizes": "46→60", "total": 20, "available": 6},
            {"id": "s11", "name": "Charcoal Classic",  "type": "3-piece",
             "color": "Charcoal",  "sizes": "48→54", "total": 9,  "available": 1},
        ]
        self._chemises = [
            {"id": "ch1", "name": "Slim Fit White",  "color": "White",
             "sizes": "XS S M L XL",    "total": 10, "available": 8},
            {"id": "ch2", "name": "Classic Oxford",  "color": "Ivory",
             "sizes": "S M L XL 2XL",   "total": 5,  "available": 5},
            {"id": "ch3", "name": "Luxury Satin",    "color": "White",
             "sizes": "M L XL 2XL",     "total": 4,  "available": 2},
        ]
        self._chaussures = [
            {"id": "sh1", "name": "Classic Black Oxford", "color": "Black",
             "sizes": "40 41 42 43", "total": 4, "available": 3},
            {"id": "sh2", "name": "Brown Derby",          "color": "Brown",
             "sizes": "41 42 43 44", "total": 4, "available": 1},
            {"id": "sh3", "name": "White Formal",         "color": "White",
             "sizes": "39 40 41 42", "total": 4, "available": 4},
        ]
        self._accessoires = [
            {"id": "ac1", "type": "Papillon", "color": "Black",     "total": 5, "available": 3},
            {"id": "ac2", "type": "Papillon", "color": "Navy Blue", "total": 3, "available": 1},
            {"id": "ac3", "type": "Cravate",  "color": "Black",     "total": 4, "available": 4},
            {"id": "ac4", "type": "Cravate",  "color": "Red",       "total": 2, "available": 0},
            {"id": "ac5", "type": "Fleur",    "color": "White",     "total": 6, "available": 5},
        ]
        self._update_stats()
        self._update_tab_counts()
        self._refresh_table()

    def _update_stats(self):
        all_items = self._costumes + self._chemises + self._chaussures + self._accessoires
        self._stats.set_value("available", sum(i["available"] for i in all_items))
        self._stats.set_value("rented",    sum(i["total"] - i["available"] for i in all_items))
        # TODO: fetch from backend
        self._stats.set_value("cleaning", 12)
        self._stats.set_value("damaged",  5)

    def _update_tab_counts(self):
        total = (len(self._costumes) + len(self._chemises) +
                 len(self._chaussures) + len(self._accessoires))
        self._tabs["all"].set_count(total)
        self._tabs["costumes"].set_count(len(self._costumes))
        self._tabs["chemises"].set_count(len(self._chemises))
        self._tabs["chaussures"].set_count(len(self._chaussures))
        self._tabs["accessoires"].set_count(len(self._accessoires))

    def _refresh_table(self):
        tab = self._active_tab
        if   tab == "all":         self._render_all()
        elif tab == "costumes":    self._render_costumes()
        elif tab == "chemises":    self._render_chemises()
        elif tab == "chaussures":  self._render_chaussures()
        elif tab == "accessoires": self._render_accessoires()

    def _filter(self, items, *keys):
        if not self._search_text:
            return items
        return [i for i in items if any(
            self._search_text in str(i.get(k, "")).lower() for k in keys)]

    def _create_actions(self, series_id):
        actions = SeriesActions()
        actions.details.connect(lambda: self.open_series_details.emit(series_id))
        actions.edit.connect(lambda: self.edit_series.emit(series_id))
        actions.delete.connect(lambda: self._confirm_delete(series_id))
        return actions

    def _render_all(self):
        self._table.set_header([
            ("ID", 1), ("Name / Type", 3), ("Category", 2),
            ("Total", 1), ("Available", 2), ("Actions", 2),
        ])
        self._table.clear_rows()
        combined = []
        for item in self._filter(self._costumes, "id", "name", "color", "type"):
            combined.append({**item, "_display": item["name"], "_cat": "Costume"})
        for item in self._filter(self._chemises, "id", "name", "color"):
            combined.append({**item, "_display": item["name"], "_cat": "Chemise"})
        for item in self._filter(self._chaussures, "id", "name", "color"):
            combined.append({**item, "_display": item["name"], "_cat": "Chaussures"})
        for item in self._filter(self._accessoires, "id", "type", "color"):
            combined.append({**item, "_display": f"{item['type']} ({item['color']})",
                             "_cat": "Accessoire"})
        if not combined:
            self._table.show_empty("search" if self._search_text else "no_costumes")
            return
        for item in combined:
            self._table.add_row([
                (item["id"], 1), (item["_display"], 3), (item["_cat"], 2),
                (str(item["total"]), 1),
                (AvailabilityBadge(item["available"], item["total"]), 2),
                (self._create_actions(item["id"]), 2),
            ])

    def _render_costumes(self):
        self._table.set_header([
            ("ID", 1), ("Series Name", 3), ("Type", 2), ("Color", 2),
            ("Sizes", 2), ("Total", 1), ("Available", 2), ("Actions", 2),
        ])
        self._table.clear_rows()
        data = self._filter(self._costumes, "id", "name", "color", "type")
        if not data:
            self._table.show_empty("search" if self._search_text else "no_costumes"); return
        for item in data:
            self._table.add_row([
                (item["id"], 1), (item["name"], 3), (item["type"], 2), (item["color"], 2),
                (item["sizes"], 2), (str(item["total"]), 1),
                (AvailabilityBadge(item["available"], item["total"]), 2),
                (self._create_actions(item["id"]), 2),
            ])

    def _render_chemises(self):
        self._table.set_header([
            ("ID", 1), ("Name", 3), ("Color", 2), ("Sizes", 3),
            ("Total", 1), ("Available", 2), ("Actions", 2),
        ])
        self._table.clear_rows()
        data = self._filter(self._chemises, "id", "name", "color")
        if not data:
            self._table.show_empty("search" if self._search_text else "no_chemises"); return
        for item in data:
            self._table.add_row([
                (item["id"], 1), (item["name"], 3), (item["color"], 2), (item["sizes"], 3),
                (str(item["total"]), 1),
                (AvailabilityBadge(item["available"], item["total"]), 2),
                (self._create_actions(item["id"]), 2),
            ])

    def _render_chaussures(self):
        self._table.set_header([
            ("ID", 1), ("Name", 3), ("Color", 2), ("Pointures", 3),
            ("Total", 1), ("Available", 2), ("Actions", 2),
        ])
        self._table.clear_rows()
        data = self._filter(self._chaussures, "id", "name", "color")
        if not data:
            self._table.show_empty("search" if self._search_text else "no_chaussures"); return
        for item in data:
            self._table.add_row([
                (item["id"], 1), (item["name"], 3), (item["color"], 2), (item["sizes"], 3),
                (str(item["total"]), 1),
                (AvailabilityBadge(item["available"], item["total"]), 2),
                (self._create_actions(item["id"]), 2),
            ])

    def _render_accessoires(self):
        self._table.set_header([
            ("ID", 1), ("Type", 2), ("Color", 2),
            ("Total", 1), ("Available", 2), ("Actions", 2),
        ])
        self._table.clear_rows()
        data = self._filter(self._accessoires, "id", "type", "color")
        if not data:
            self._table.show_empty("search" if self._search_text else "no_accessoires"); return
        for item in data:
            self._table.add_row([
                (item["id"], 1), (item["type"], 2), (item["color"], 2),
                (str(item["total"]), 1),
                (AvailabilityBadge(item["available"], item["total"]), 2),
                (self._create_actions(item["id"]), 2),
            ])

    def _confirm_delete(self, series_id):
        if confirm_delete(series_id, "This will permanently remove all pieces in this series.",
                          parent=self):
            self.delete_series.emit(series_id)

    def filter_by_text(self, text):
        self._on_search(text)

    def refresh(self):
        self._update_stats()
        self._update_tab_counts()
        self._refresh_table()

    def set_data(self, costumes, chemises, chaussures, accessoires):
        self._costumes    = costumes
        self._chemises    = chemises
        self._chaussures  = chaussures
        self._accessoires = accessoires
        self.refresh()