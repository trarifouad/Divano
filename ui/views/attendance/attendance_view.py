"""
Improved Attendance View
Professional dashboard style improvements
"""

from __future__ import annotations

import calendar
from datetime import date, datetime

import qtawesome as qta
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from ui.widgets.action_buttons import Btn
from ui.widgets.data_table import DataTable


SHIFT_ABSENT = "absent"
SHIFT_FULL = "full"
SHIFT_MORNING = "morning"
SHIFT_AFTERNOON = "afternoon"

SHIFT_LABELS = {
    SHIFT_FULL: "F",
    SHIFT_MORNING: "M",
    SHIFT_AFTERNOON: "A",
    SHIFT_ABSENT: "—",
}

SHIFT_OBJ = {
    SHIFT_FULL: "att_cell_full",
    SHIFT_MORNING: "att_cell_morning",
    SHIFT_AFTERNOON: "att_cell_afternoon",
    SHIFT_ABSENT: "att_cell_absent",
}

_STUB_EMPLOYEES = [
    {"user_id": 1, "full_name": "fouad", "daily_rate": 2000, "role": "owner"},
    {"user_id": 2, "full_name": "tksbt", "daily_rate": 1500, "role": "staff"},
    {"user_id": 3, "full_name": "karim", "daily_rate": 1500, "role": "staff"},
]

CELL_W = 36
CELL_H = 34
NAME_W = 150


class _ShiftCell(QPushButton):

    clicked_cell = pyqtSignal(int, date)

    def __init__(self, employee_id: int, day: date, shift: str = SHIFT_ABSENT, parent=None):
        super().__init__(parent)

        self._employee_id = employee_id
        self._day = day

        self.setFixedSize(CELL_W, CELL_H)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self.set_shift(shift)

        self.clicked.connect(
            lambda: self.clicked_cell.emit(self._employee_id, self._day)
        )

    def set_shift(self, shift: str):

        self._shift = shift

        self.setText(SHIFT_LABELS.get(shift, "—"))
        self.setObjectName(SHIFT_OBJ.get(shift, "att_cell_absent"))

        self.style().unpolish(self)
        self.style().polish(self)
        self.update()


class AttendanceView(QWidget):

    def _on_cell_clicked(self, employee_id: int, day: date):
        key = (employee_id, day)
        current = self._data.get(key, SHIFT_ABSENT)
        order = [
            SHIFT_ABSENT,
            SHIFT_MORNING,
            SHIFT_AFTERNOON,
            SHIFT_FULL,
        ]
        idx = order.index(current)
        new_shift = order[(idx + 1) % len(order)]
        self._data[key] = new_shift
        if key in self._cells:
            self._cells[key].set_shift(new_shift)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setObjectName("view_content")

        self._data = {}
        self._cells = {}

        self._build_ui()
        self._load_month()

    # ------------------------------------------------
    # UI
    # ------------------------------------------------

    def _build_ui(self):

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 24)
        root.setSpacing(16)

        # Top actions row
        actions_row = QHBoxLayout()
        actions_row.addStretch()

        btn_group = QFrame()
        btn_layout = QHBoxLayout(btn_group)
        btn_layout.setContentsMargins(0, 0, 0, 0)
        btn_layout.setSpacing(8)

        self._export_btn = Btn(
            "Export Excel",
            icon="fa5s.file-excel",
            style="secondary",
            size=36,
        )

        self._bulk_btn = Btn(
            "Record Today",
            icon="fa5s.bolt",
            style="primary",
            size=36,
        )

        self._bulk_btn.clicked.connect(self._open_bulk_dialog)

        btn_layout.addWidget(self._export_btn)
        btn_layout.addWidget(self._bulk_btn)

        actions_row.addWidget(btn_group)

        root.addLayout(actions_row)

        # Tabs
        tab_row = QHBoxLayout()

        self._tab_record_btn = self._make_tab("Record")
        self._tab_report_btn = self._make_tab("Report")

        self._tab_record_btn.setChecked(True)

        self._tab_record_btn.clicked.connect(lambda: self._switch_tab(0))
        self._tab_report_btn.clicked.connect(lambda: self._switch_tab(1))

        tab_row.addWidget(self._tab_record_btn)
        tab_row.addWidget(self._tab_report_btn)
        tab_row.addStretch()

        root.addLayout(tab_row)

        self._stack = QStackedWidget()
        self._stack.addWidget(self._build_grid_page())
        self._stack.addWidget(self._build_report_page())

        root.addWidget(self._stack, 1)

    def _make_tab(self, text):

        btn = QPushButton(text)
        btn.setObjectName("res_filter_tab")
        btn.setCheckable(True)
        btn.setFixedHeight(32)
        btn.setMinimumWidth(90)
        return btn

    def _switch_tab(self, idx):

        self._stack.setCurrentIndex(idx)

        self._tab_record_btn.setChecked(idx == 0)
        self._tab_report_btn.setChecked(idx == 1)

        if idx == 1:
            self._refresh_report()

    # ------------------------------------------------
    # GRID PAGE
    # ------------------------------------------------

    def _build_grid_page(self):

        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setSpacing(12)

        lay.addLayout(self._build_grid_controls())
        lay.addWidget(self._build_grid_scroll(), 1)

        return page

    def _build_grid_controls(self):

        row = QHBoxLayout()

        row.addStretch()

        lbl = QLabel("Month:")
        lbl.setObjectName("filter_label")
        row.addWidget(lbl)

        self._month_combo = self._make_combo(150)

        for m in range(1, 13):
            self._month_combo.addItem(
                datetime(2000, m, 1).strftime("%B"), m
            )

        self._month_combo.setCurrentIndex(date.today().month - 1)
        self._month_combo.currentIndexChanged.connect(self._on_period_changed)

        row.addWidget(self._month_combo)

        self._year_combo = self._make_combo(90)

        cur = date.today().year
        for y in range(cur - 1, cur + 2):
            self._year_combo.addItem(str(y), y)

        self._year_combo.setCurrentIndex(1)
        self._year_combo.currentIndexChanged.connect(self._on_period_changed)

        row.addWidget(self._year_combo)

        return row

    def _make_combo(self, width):

        c = QComboBox()
        c.setObjectName("att_combo")
        c.setFixedHeight(36)
        c.setMinimumWidth(width)
        return c

    # ------------------------------------------------
    # GRID TABLE
    # ------------------------------------------------

    def _build_grid_scroll(self):

        container = QFrame()
        container.setObjectName("data_table")

        vlay = QVBoxLayout(container)
        vlay.setContentsMargins(0, 0, 0, 0)

        self._hdr_frame = QFrame()
        self._hdr_frame.setObjectName("table_header_row")
        self._hdr_frame.setFixedHeight(60)  # Increased height for table header

        self._hdr_layout = QHBoxLayout(self._hdr_frame)
        self._hdr_layout.setSpacing(3)  # Add space between day columns

        vlay.addWidget(self._hdr_frame)

        self._body_scroll = QScrollArea()
        self._body_scroll.setWidgetResizable(True)
        self._body_scroll.setFrameShape(QFrame.Shape.NoFrame)

        self._body_inner = QWidget()
        self._body_layout = QVBoxLayout(self._body_inner)

        self._body_scroll.setWidget(self._body_inner)

        vlay.addWidget(self._body_scroll, 1)

        return container

    # ------------------------------------------------
    # DATA
    # ------------------------------------------------

    def _load_month(self):

        while self._hdr_layout.count():
            item = self._hdr_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        year = self._year_combo.currentData()
        month = self._month_combo.currentData()

        _, num_days = calendar.monthrange(year, month)

        name_hdr = QLabel("EMPLOYEE")
        name_hdr.setObjectName("table_header_cell")
        name_hdr.setFont(QFont("Poppins", 10, QFont.Weight.Bold))
        name_hdr.setFixedWidth(NAME_W)

        self._hdr_layout.addWidget(name_hdr)


        for d in range(1, num_days + 1):
            day_date = date(year, month, d)
            is_today = day_date == date.today()
            day_name = day_date.strftime('%a')  # e.g., 'Sun', 'Mon', ...
            # Show day name above day number
            hdr = QLabel(f"<div style='line-height:1.2'><b>{day_name}</b><br>{d}</div>")
            hdr.setObjectName("table_header_cell")
            hdr.setFixedSize(CELL_W + 3, 54)  # Increased height for clarity
            hdr.setAlignment(Qt.AlignmentFlag.AlignCenter)
            hdr.setTextFormat(Qt.TextFormat.RichText)
            if is_today:
                hdr.setStyleSheet(
                    "background:#FFE082;color:#1C2C55;font-weight:600;border-radius:4px;"
                )
            self._hdr_layout.addWidget(hdr)

        self._hdr_layout.addStretch()

        # Clear body rows
        while self._body_layout.count():
            item = self._body_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Build employee rows
        for emp in _STUB_EMPLOYEES:
            row_w = self._build_emp_row(
                emp,
                year,
                month,
                num_days
            )
            self._body_layout.addWidget(row_w)

        self._body_layout.addStretch()
    def _build_emp_row(self, emp: dict, year: int, month: int, num_days: int):

        row = QFrame()
        row.setObjectName("table_row")
        row.setFixedHeight(48)

        lay = QHBoxLayout(row)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(3)  # Add space between day columns

        # Employee name
        name_lbl = QLabel(f"👤  {emp['full_name'].capitalize()}")
        name_lbl.setObjectName("table_cell")
        name_lbl.setFixedWidth(NAME_W)
        name_lbl.setAlignment(
        Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft
        )
        name_lbl.setContentsMargins(12, 0, 0, 0)

        lay.addWidget(name_lbl)

    # Attendance cells
        for d in range(1, num_days + 1):

            day_date = date(year, month, d)

            shift = self._data.get(
                (emp["user_id"], day_date),
                SHIFT_ABSENT
            )

            cell = _ShiftCell(emp["user_id"], day_date, shift)

            cell.clicked_cell.connect(self._on_cell_clicked)

            self._cells[(emp["user_id"], day_date)] = cell

            wrapper = QWidget()
            wrapper.setFixedWidth(CELL_W + 3)

            wlay = QHBoxLayout(wrapper)
            wlay.setContentsMargins(0, 0, 0, 0)
            wlay.setAlignment(Qt.AlignmentFlag.AlignCenter)

            wlay.addWidget(cell)

            lay.addWidget(wrapper)

        lay.addStretch()

        return row
    def _on_period_changed(self):
        self._load_month()

    # ------------------------------------------------
    # BULK
    # ------------------------------------------------

    def _open_bulk_dialog(self):
        from ui.views.attendance.attendance_record_dialog import BulkAttendanceDialog
        today = date.today()
        current = {emp["user_id"]: self._data.get((emp["user_id"], today), SHIFT_ABSENT) for emp in _STUB_EMPLOYEES}
        dlg = BulkAttendanceDialog(_STUB_EMPLOYEES, today, current, parent=self)
        if dlg.exec():
            for emp in _STUB_EMPLOYEES:
                shift = dlg._selectors[emp["user_id"]].checkedButton().property("shift")
                self._data[(emp["user_id"], today)] = shift
                if (emp["user_id"], today) in self._cells:
                    self._cells[(emp["user_id"], today)].set_shift(shift)

    # ------------------------------------------------
    # REPORT PAGE
    # ------------------------------------------------

    def _build_report_page(self):

        page = QWidget()
        lay = QVBoxLayout(page)

        self._report_table = DataTable()

        self._report_table.set_header([
            ("Employee", 3),
            ("Full Days", 2),
            ("Morning", 2),
            ("Afternoon", 2),
            ("Days Worked", 2),
            ("Hours", 2),
            ("Salary (DZD)", 3),
        ])

        lay.addWidget(self._report_table, 1)

        return page

    # ------------------------------------------------
    # REPORT DATA
    # ------------------------------------------------

    def _refresh_report(self):

        self._report_table.clear_rows()

        year = date.today().year
        month = date.today().month

        _, num_days = calendar.monthrange(year, month)

        total_days = 0
        total_hours = 0
        total_salary = 0

        for emp in _STUB_EMPLOYEES:

            full = morning = afternoon = 0

            days = full + morning + afternoon
            hours = full * 11 + morning * 4 + afternoon * 6
            rate = emp.get("daily_rate", 0)

            salary = int(
                full * rate
                + morning * rate * 4 / 11
                + afternoon * rate * 6 / 11
            )

            total_days += days
            total_hours += hours
            total_salary += salary

            self._report_table.add_row([
                (emp["full_name"].capitalize(), 3),
                (str(full), 2),
                (str(morning), 2),
                (str(afternoon), 2),
                (str(days), 2),
                (str(hours), 2),
                (f"{salary:,}", 3),
            ])