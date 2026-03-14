"""
Attendance dialogs – table‑based version with built‑in styles.
"""

from __future__ import annotations

from datetime import date

import qtawesome as qta
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QButtonGroup,
    QDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QRadioButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ui.widgets.action_buttons import Btn
from ui.views.attendance.attendance_view import (
    SHIFT_ABSENT,
    SHIFT_AFTERNOON,
    SHIFT_FULL,
    SHIFT_MORNING,
)

_SHIFT_META = {
    SHIFT_FULL:      ("Full day",  "09:00 – 20:00", "fa5s.sun"),
    SHIFT_MORNING:   ("Morning",   "09:00 – 13:00", "fa5s.cloud-sun"),
    SHIFT_AFTERNOON: ("Afternoon", "14:00 – 20:00", "fa5s.moon"),
    SHIFT_ABSENT:    ("Absent",    "—",              "fa5s.times-circle"),
}

_ALL_SHIFTS = (SHIFT_FULL, SHIFT_MORNING, SHIFT_AFTERNOON, SHIFT_ABSENT)


class BulkAttendanceDialog(QDialog):
    """
    Record today's shifts for ALL employees at once.

    Uses a QTableWidget to display employees and radio buttons.
    """

    def __init__(
        self,
        employees: list[dict],
        day: date,
        current_shifts: dict[int, str],
        parent=None,
    ):
        super().__init__(parent)
        self._employees = employees
        self._day = day
        self._selectors: dict[int, QButtonGroup] = {}

        self.setWindowTitle("Record Today's Attendance")
        self.setMinimumWidth(600)
        self.setObjectName("form_body")

        self._build_ui(current_shifts)
        self._apply_styles()

    def _build_ui(self, current_shifts: dict[int, str]) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        layout.addWidget(self._build_header())
        layout.addWidget(self._build_table(current_shifts), 1)
        layout.addWidget(self._build_footer())

    def _build_header(self) -> QFrame:
        hdr = QFrame()
        hdr.setObjectName("form_header")
        hdr.setFixedHeight(56)
        hdr.setStyleSheet(
            "QFrame#form_header {"
            " background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            " stop:0 #1C2C55, stop:1 #2A4070); }"
        )

        lay = QHBoxLayout(hdr)
        lay.setContentsMargins(16, 0, 16, 0)
        lay.setSpacing(10)

        icon_lbl = QLabel()
        icon_lbl.setObjectName("form_header_icon")
        icon_lbl.setPixmap(qta.icon("fa5s.bolt", color="white").pixmap(20, 20))
        lay.addWidget(icon_lbl)

        col = QVBoxLayout()
        col.setSpacing(1)

        title = QLabel("Record Today")
        title.setObjectName("form_header_title")

        sub = QLabel(self._day.strftime("%A, %d %B %Y"))
        sub.setObjectName("form_header_subtitle")

        col.addWidget(title)
        col.addWidget(sub)
        lay.addLayout(col)
        lay.addStretch()

        return hdr

    def _build_table(self, current_shifts: dict[int, str]) -> QTableWidget:
        table = QTableWidget()
        table.setObjectName("attendance_bulk_table")
        table.setColumnCount(5)
        table.setRowCount(len(self._employees))
        table.setHorizontalHeaderLabels(
            ["Employee", "Full\n09–20", "Morning\n09–13", "Afternoon\n14–20", "Absent"]
        )
        table.verticalHeader().setVisible(False)
        table.setShowGrid(False)
        table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)

        header = table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        table.setColumnWidth(0, 140)
        for col in range(1, 5):
            header.setSectionResizeMode(col, QHeaderView.ResizeMode.Stretch)

        header.setObjectName("table_header")

        for row, emp in enumerate(self._employees):
            name_item = QTableWidgetItem(emp["full_name"].capitalize())
            name_item.setFlags(name_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            table.setItem(row, 0, name_item)

            group = QButtonGroup(self)
            self._selectors[emp["user_id"]] = group
            current = current_shifts.get(emp["user_id"], SHIFT_ABSENT)

            for col, shift in enumerate(_ALL_SHIFTS, start=1):
                radio = QRadioButton()
                radio.setProperty("shift", shift)
                radio.setChecked(shift == current)
                group.addButton(radio)

                cell_widget = QWidget()
                cell_layout = QHBoxLayout(cell_widget)
                cell_layout.setContentsMargins(0, 0, 0, 0)
                cell_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
                cell_layout.addWidget(radio)
                table.setCellWidget(row, col, cell_widget)

        return table

    def _build_footer(self) -> QFrame:
        footer = QFrame()
        footer.setObjectName("res_form_footer")
        footer.setFixedHeight(52)

        lay = QHBoxLayout(footer)
        lay.setContentsMargins(16, 8, 16, 8)
        lay.setSpacing(8)

        absent_all = QPushButton("Mark All Absent")
        absent_all.setObjectName("att_quick_action")
        absent_all.clicked.connect(lambda: self._quick_fill(SHIFT_ABSENT))

        full_all = QPushButton("Mark All Full Day")
        full_all.setObjectName("att_quick_action")
        full_all.clicked.connect(lambda: self._quick_fill(SHIFT_FULL))

        cancel_btn = Btn("Cancel", style="ghost", size=34)
        cancel_btn.clicked.connect(self.reject)

        save_btn = Btn("Save All", icon="fa5s.check", style="primary", size=34)
        save_btn.clicked.connect(self.accept)

        lay.addWidget(absent_all)
        lay.addWidget(full_all)
        lay.addStretch()
        lay.addWidget(cancel_btn)
        lay.addWidget(save_btn)

        return footer

    def _quick_fill(self, shift: str) -> None:
        for group in self._selectors.values():
            for btn in group.buttons():
                if btn.property("shift") == shift:
                    btn.setChecked(True)
                    break

    def get_result(self) -> dict[int, str]:
        result = {}
        for emp_id, group in self._selectors.items():
            checked = group.checkedButton()
            result[emp_id] = checked.property("shift") if checked else SHIFT_ABSENT
        return result

    def _apply_styles(self) -> None:
        """Apply stylesheet to the dialog to match the provided image."""
        self.setStyleSheet("""
            /* Dialog background */
            #form_body {
                background-color: #f8f9fc;
            }

            /* Table styling */
            QTableWidget#attendance_bulk_table {
                border: none;
                background-color: white;
                alternate-background-color: #f2f4f8;
                gridline-color: transparent;
            }

            QTableWidget#attendance_bulk_table::item {
                padding: 0px;
                border-bottom: 1px solid #e9ecef;
            }

            /* Horizontal header */
            QHeaderView#table_header::section {
                background-color: #e9ecef;
                color: #495057;
                font-weight: 600;
                padding: 8px 4px;
                border: none;
                border-right: 1px solid #ced4da;
            }
            QHeaderView#table_header::section:last {
                border-right: none;
            }

            /* Radio buttons - custom indicator to look like the image */
            QRadioButton {
                spacing: 0px;
            }
            QRadioButton::indicator {
                width: 18px;
                height: 18px;
                border-radius: 9px;
                border: 2px solid #adb5bd;
                background: white;
            }
            QRadioButton::indicator:checked {
                border: 2px solid #2A4070;
                background: #2A4070;
            }
            QRadioButton::indicator:hover {
                border: 2px solid #1C2C55;
            }

            /* Quick action buttons (Mark All Absent / Full Day) */
            QPushButton#att_quick_action {
                background-color: transparent;
                color: #2A4070;
                border: 1px solid #2A4070;
                border-radius: 17px;
                padding: 6px 16px;
                font-weight: 500;
            }
            QPushButton#att_quick_action:hover {
                background-color: #2A4070;
                color: white;
            }
            QPushButton#att_quick_action:pressed {
                background-color: #1C2C55;
                border-color: #1C2C55;
            }

            /* Footer background */
            QFrame#res_form_footer {
                background-color: white;
                border-top: 1px solid #dee2e6;
            }
        """)