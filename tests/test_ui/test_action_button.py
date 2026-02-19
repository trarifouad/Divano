"""
test.py — Demo for action_buttons.py
Run with: python test.py
"""

import sys
from PyQt6.QtWidgets import (
    QApplication, QScrollArea, QWidget,
    QVBoxLayout, QHBoxLayout, QLabel,
)
from PyQt6.QtGui import QFont

# ── QApplication MUST come first ──────────────────────────────
app = QApplication(sys.argv)

# ── NOW it's safe to import widgets ───────────────────────────
from ui.widgets.action_buttons import (
    Btn, IconBtn, Footer,
    ClientActions, SeriesActions, PieceActions,
    ReservationActions, PaymentActions, CleaningActions,
    btn_new_reservation, btn_add_client, btn_add_series,
    btn_add_piece, btn_record_payment,
    btn_check_in, btn_check_out, btn_extend,
    btn_cancel_res, btn_export_pdf,
)

# ── Build the demo window ──────────────────────────────────────
win = QScrollArea()
win.setWindowTitle("action_buttons — Demo")
win.setWidgetResizable(True)

container = QWidget()
container.setStyleSheet("background: #F5F5F5;")
main = QVBoxLayout(container)
main.setContentsMargins(30, 30, 30, 40)
main.setSpacing(16)


def section(title):
    lbl = QLabel(title)
    lbl.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
    lbl.setStyleSheet(
        "color:#1F4788; border-bottom:2px solid #1F4788;"
        "padding-bottom:4px; background:transparent; margin-top:12px;"
    )
    main.addWidget(lbl)


def row(*widgets):
    r = QHBoxLayout()
    r.setSpacing(8)
    for w in widgets:
        r.addWidget(w)
    r.addStretch()
    main.addLayout(r)


def sub(text):
    lbl = QLabel(f"  {text}")
    lbl.setStyleSheet("color:#6C757D; background:transparent;")
    main.addWidget(lbl)


# ── Solid style variants ───────────────────────────────────────
section("Btn — solid styles")
row(
    Btn("Primary",  "fa5s.star",                 "primary"),
    Btn("Secondary","fa5s.info-circle",           "secondary"),
    Btn("Danger",   "fa5s.trash-alt",             "danger"),
    Btn("Warning",  "fa5s.exclamation-triangle",  "warning"),
    Btn("Success",  "fa5s.check",                 "success"),
    Btn("Purple",   "fa5s.broom",                 "purple"),
)

# ── Outline variants ───────────────────────────────────────────
section("Btn — outline styles")
row(
    Btn("Cancel Reservation", "fa5s.ban",           "danger",  outline=True),
    Btn("Record Payment",     "fa5s.check",         "success", outline=True),
    Btn("Extend",             "fa5s.calendar-plus", "warning", outline=True),
)

# ── Icon-only buttons ──────────────────────────────────────────
section("IconBtn — for table rows")
row(
    IconBtn("fa5s.eye",       "#2E75B6", "View"),
    IconBtn("fa5s.edit",      "#F57C00", "Edit"),
    IconBtn("fa5s.trash-alt", "#DC3545", "Delete"),
    IconBtn("fa5s.check",     "#28A745", "Complete"),
    IconBtn("fa5s.print",     "#495057", "Print"),
)

# ── Row action groups ──────────────────────────────────────────
section("Row Action Groups")
for label, widget in [
    ("ClientActions",      ClientActions()),
    ("SeriesActions",      SeriesActions()),
    ("PieceActions",       PieceActions()),
    ("ReservationActions", ReservationActions()),
    ("PaymentActions",     PaymentActions()),
    ("CleaningActions",    CleaningActions()),
]:
    sub(label)
    main.addWidget(widget)

# ── Footer presets ─────────────────────────────────────────────
section("Footer Presets")
for preset in ["save_cancel", "confirm_cancel", "delete_cancel",
               "wizard", "wizard_finish", "close"]:
    sub(preset)
    main.addWidget(Footer(preset))

# ── Standalone helpers ─────────────────────────────────────────
section("Standalone Helper Buttons")
row(btn_new_reservation(), btn_add_client(), btn_add_series(),
    btn_add_piece(), btn_record_payment())
row(btn_check_in(), btn_check_out(), btn_extend(),
    btn_cancel_res(), btn_export_pdf())

# ── Signal demo ────────────────────────────────────────────────
section("Signal Demo — check terminal output when clicking")
demo_actions = ClientActions()
demo_actions.view.connect(lambda: print("✅ view signal fired"))
demo_actions.edit.connect(lambda: print("✅ edit signal fired"))
demo_actions.reserve.connect(lambda: print("✅ reserve signal fired"))
demo_actions.delete.connect(lambda: print("✅ delete signal fired"))
main.addWidget(demo_actions)

demo_footer = Footer("save_cancel")
demo_footer.save.connect(lambda: print("✅ save signal fired"))
demo_footer.cancel.connect(lambda: print("✅ cancel signal fired"))
main.addWidget(demo_footer)

main.addStretch()

# ── Show ───────────────────────────────────────────────────────
win.setWidget(container)
win.resize(1050, 750)
win.show()

sys.exit(app.exec())