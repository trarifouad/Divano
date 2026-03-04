"""
action_buttons.py
=================
Button library for the Costume Rental Management System.
Uses QtAwesome for icons — install with: pip install qtawesome

QUICK IMPORT:
    from widgets.action_buttons import (
        Btn, IconBtn,
        ClientActions, SeriesActions, PieceActions,
        ReservationActions, PaymentActions, CleaningActions,
        Footer,
    )
"""

from PyQt6.QtWidgets import QPushButton, QWidget, QHBoxLayout
from PyQt6.QtCore import pyqtSignal, Qt, QSize
from PyQt6.QtGui import QFont, QCursor
import qtawesome as qta


# ─────────────────────────────────────────────────────────────
#  COLORS  (single source of truth)
# ─────────────────────────────────────────────────────────────

C = {
    "primary":   ("#1F4788", "#163561"),
    "secondary": ("#FFFFFF", "#F0F2F5"),
    "danger":    ("#DC3545", "#C82333"),
    "warning":   ("#F57C00", "#E65100"),
    "success":   ("#28A745", "#218838"),
    "purple":    ("#9C27B0", "#7B1FA2"),
    "ghost":     ("transparent", "#F0F2F5"),
}

ICON_COLOR = {
    "primary":   "#FFFFFF",
    "secondary": "#495057",
    "danger":    "#FFFFFF",
    "warning":   "#FFFFFF",
    "success":   "#FFFFFF",
    "purple":    "#FFFFFF",
    "ghost":     "#495057",
}


# ─────────────────────────────────────────────────────────────
#  BASE BUTTON
# ─────────────────────────────────────────────────────────────

class Btn(QPushButton):
    """
    Universal button. All other buttons are created from this.

    Args:
        label   : Button text (empty = icon-only)
        icon    : QtAwesome icon name e.g. "fa5s.save"
        style   : "primary" | "secondary" | "danger" |
                  "warning" | "success" | "purple" | "ghost"
        outline : Show as outline variant (white bg, colored border)
        size    : (width, height) or just height int — 0 = auto
        icon_sz : Icon size in pixels
    """

    def __init__(
        self,
        label: str = "",
        icon: str = "",
        style: str = "primary",
        outline: bool = False,
        size: int | tuple = 34,
        icon_sz: int = 14,
        parent=None,
    ):
        super().__init__(parent)

        bg, hover = C.get(style, C["primary"])
        fg = ICON_COLOR.get(style, "#FFFFFF")

        if outline:
            self.setStyleSheet(f"""
                QPushButton {{
                    background: white;
                    color: {bg};
                    border: 1.5px solid {bg};
                    border-radius: 6px;
                    padding: 0 14px;
                    font-size: 10pt;
                    font-family: Segoe UI;
                    font-weight: 600;
                }}
                QPushButton:hover {{ background: #18{bg[1:]}; }}
                QPushButton:pressed {{ background: #30{bg[1:]}; }}
                QPushButton:disabled {{ background: #F0F2F5; color: #ADB5BD; border-color: #CED4DA; }}
            """)
            icon_color = bg
        else:
            border = "none" if style != "secondary" else "1.5px solid #CED4DA"
            text_color = "#495057" if style == "secondary" else fg
            self.setStyleSheet(f"""
                QPushButton {{
                    background: {bg};
                    color: {text_color};
                    border: {border};
                    border-radius: 6px;
                    padding: 0 14px;
                    font-size: 10pt;
                    font-family: Segoe UI;
                    font-weight: 600;
                }}
                QPushButton:hover {{ background: {hover}; }}
                QPushButton:pressed {{ background: {hover}; padding: 1px 14px 0 14px; }}
                QPushButton:disabled {{ background: #E9ECEF; color: #ADB5BD; border: none; }}
            """)
            icon_color = text_color if style == "secondary" else fg

        if icon:
            self.setIcon(qta.icon(icon, color=icon_color))
            self.setIconSize(QSize(icon_sz, icon_sz))

        if label:
            self.setText(("  " if icon else "") + label)

        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        if isinstance(size, tuple):
            w, h = size
            self.setFixedSize(w, h)
        else:
            self.setFixedHeight(size)


# ─────────────────────────────────────────────────────────────
#  ICON-ONLY BUTTON
# ─────────────────────────────────────────────────────────────

class IconBtn(QPushButton):
    """
    Small square icon-only button for table rows.

    Args:
        icon    : QtAwesome icon name e.g. "fa5s.edit"
        color   : Icon color (hex)
        tooltip : Hover tooltip text
        sz      : Button size (width = height)
        icon_sz : Icon size in pixels
    """

    def __init__(
        self,
        icon: str,
        color: str = "#495057",
        tooltip: str = "",
        sz: int = 34,
        icon_sz: int = 16,
        parent=None,
    ):
        super().__init__(parent)
        self.setIcon(qta.icon(icon, color=color))
        self.setIconSize(QSize(icon_sz, icon_sz))
        self.setFixedSize(sz, sz)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        if tooltip:
            self.setToolTip(tooltip)
        self.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                border: none;
                border-radius: {sz // 2}px;
            }}
            QPushButton:hover {{ background: {color}1A; }}
            QPushButton:pressed {{ background: {color}33; }}
        """)


# ─────────────────────────────────────────────────────────────
#  SHARED HELPER — compact horizontal icon-button group
# ─────────────────────────────────────────────────────────────

def _action_layout(parent: QWidget) -> QHBoxLayout:
    """Return a pre-configured QHBoxLayout for action button groups."""
    lay = QHBoxLayout(parent)
    lay.setContentsMargins(4, 2, 4, 2)
    lay.setSpacing(6)
    lay.setAlignment(Qt.AlignmentFlag.AlignLeft)
    return lay


# ─────────────────────────────────────────────────────────────
#  ROW ACTION GROUPS  (pre-wired icon buttons for tables)
# ─────────────────────────────────────────────────────────────

class ClientActions(QWidget):
    """Row actions for client table: View · Edit · Delete"""
    view   = pyqtSignal()
    edit   = pyqtSignal()
    delete = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        v = IconBtn("fa5s.eye",       "#2E75B6", "View")
        e = IconBtn("fa5s.edit",      "#F57C00", "Edit")
        d = IconBtn("fa5s.trash-alt", "#DC3545", "Delete")
        v.clicked.connect(self.view)
        e.clicked.connect(self.edit)
        d.clicked.connect(self.delete)
        lay = _action_layout(self)
        for b in (v, e, d):
            lay.addWidget(b)


class SeriesActions(QWidget):
    """Row actions for series table: Details · Edit · Delete"""
    details = pyqtSignal()
    edit    = pyqtSignal()
    delete  = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        dt = IconBtn("fa5s.list-alt",  "#1F4788", "Details")
        e  = IconBtn("fa5s.edit",      "#F57C00", "Edit")
        d  = IconBtn("fa5s.trash-alt", "#DC3545", "Delete")
        dt.clicked.connect(self.details)
        e.clicked.connect(self.edit)
        d.clicked.connect(self.delete)
        lay = _action_layout(self)
        for b in (dt, e, d):
            lay.addWidget(b)


class PieceActions(QWidget):
    """Row actions for piece table: View · Edit · Damaged · Cleaning · Delete"""
    view     = pyqtSignal()
    edit     = pyqtSignal()
    damaged  = pyqtSignal()
    cleaning = pyqtSignal()
    delete   = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        v  = IconBtn("fa5s.eye",                  "#2E75B6", "View")
        e  = IconBtn("fa5s.edit",                 "#F57C00", "Edit")
        dm = IconBtn("fa5s.exclamation-triangle", "#795548", "Mark Damaged")
        cl = IconBtn("fa5s.broom",                "#9C27B0", "Send to Cleaning")
        d  = IconBtn("fa5s.trash-alt",            "#DC3545", "Delete")
        v.clicked.connect(self.view)
        e.clicked.connect(self.edit)
        dm.clicked.connect(self.damaged)
        cl.clicked.connect(self.cleaning)
        d.clicked.connect(self.delete)
        lay = _action_layout(self)
        for b in (v, e, dm, cl, d):
            lay.addWidget(b)


class ReservationActions(QWidget):
    """Row actions for reservation table: View · Edit · Check-In · Cancel"""
    view    = pyqtSignal()
    edit    = pyqtSignal()
    checkin = pyqtSignal()
    cancel  = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        v  = IconBtn("fa5s.eye",          "#2E75B6", "View")
        e  = IconBtn("fa5s.edit",         "#F57C00", "Edit")
        ci = IconBtn("fa5s.sign-in-alt",  "#28A745", "Check In")
        c  = IconBtn("fa5s.times-circle", "#DC3545", "Cancel")
        v.clicked.connect(self.view)
        e.clicked.connect(self.edit)
        ci.clicked.connect(self.checkin)
        c.clicked.connect(self.cancel)
        lay = _action_layout(self)
        for b in (v, e, ci, c):
            lay.addWidget(b)


class ReservationRowActions(QWidget):
    """
    Context-aware row actions for the reservation table.
    Only shows buttons that are valid for the current status.

    Workflow:
        unconfirmed ──[collect_deposit]──▶ confirmed
        confirmed   ──[checkout]─────────▶ picked_up
        picked_up   ──[checkin]──────────▶ returned
        unconfirmed / confirmed ──[cancel]▶ cancelled

    Visible buttons per status:
        unconfirmed  →  👁 View  |  💰 Collect Deposit  |  ✏ Edit  |  ✕ Cancel
        confirmed    →  👁 View  |  ✏ Edit  |  → Check Out  |  ✕ Cancel
        picked_up    →  👁 View  |  ← Check In
        returned     →  👁 View
        cancelled    →  👁 View
    """

    view            = pyqtSignal()
    collect_deposit = pyqtSignal()   # unconfirmed → confirmed
    checkout        = pyqtSignal()   # confirmed   → picked_up
    checkin         = pyqtSignal()   # picked_up   → returned
    edit            = pyqtSignal()   # unconfirmed / confirmed only
    cancel          = pyqtSignal()   # unconfirmed / confirmed only

    def __init__(self, status: str, parent=None):
        super().__init__(parent)
        lay = _action_layout(self)
        s = status.lower().strip()

        # View — always present
        v = IconBtn("fa5s.eye", "#2E75B6", "View Details")
        v.clicked.connect(self.view)
        lay.addWidget(v)

        if s == "unconfirmed":
            dep = IconBtn("fa5s.dollar-sign",  "#28A745", "Collect Deposit → Confirm")
            e   = IconBtn("fa5s.edit",         "#F57C00", "Edit")
            c   = IconBtn("fa5s.times-circle", "#DC3545", "Cancel Reservation")
            dep.clicked.connect(self.collect_deposit)
            e.clicked.connect(self.edit)
            c.clicked.connect(self.cancel)
            for b in (dep, e, c):
                lay.addWidget(b)

        elif s == "confirmed":
            e  = IconBtn("fa5s.edit",         "#F57C00", "Edit")
            co = IconBtn("fa5s.sign-out-alt", "#1F4788", "Check Out — Hand Costume to Client")
            c  = IconBtn("fa5s.times-circle", "#DC3545", "Cancel Reservation")
            e.clicked.connect(self.edit)
            co.clicked.connect(self.checkout)
            c.clicked.connect(self.cancel)
            for b in (e, co, c):
                lay.addWidget(b)

        elif s == "picked_up":
            ci = IconBtn("fa5s.sign-in-alt", "#9C27B0", "Check In — Costume Returned")
            ci.clicked.connect(self.checkin)
            lay.addWidget(ci)

        # returned / cancelled → View only (already added above)


class PaymentActions(QWidget):
    """Row actions for payment table: View · Receipt · Refund · Delete"""
    view   = pyqtSignal()
    print_ = pyqtSignal()
    refund = pyqtSignal()
    delete = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        v = IconBtn("fa5s.eye",       "#2E75B6", "View")
        p = IconBtn("fa5s.print",     "#495057", "Print Receipt")
        r = IconBtn("fa5s.undo",      "#F57C00", "Refund")
        d = IconBtn("fa5s.trash-alt", "#DC3545", "Delete")
        v.clicked.connect(self.view)
        p.clicked.connect(self.print_)
        r.clicked.connect(self.refund)
        d.clicked.connect(self.delete)
        lay = _action_layout(self)
        for b in (v, p, r, d):
            lay.addWidget(b)


class CleaningActions(QWidget):
    """Row actions for cleaning queue: View Piece · Mark Complete · Damaged"""
    view     = pyqtSignal()
    complete = pyqtSignal()
    damaged  = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        v = IconBtn("fa5s.eye",                  "#2E75B6", "View Piece")
        c = IconBtn("fa5s.check-circle",         "#28A745", "Mark Complete")
        d = IconBtn("fa5s.exclamation-triangle", "#795548", "Mark Damaged")
        v.clicked.connect(self.view)
        c.clicked.connect(self.complete)
        d.clicked.connect(self.damaged)
        lay = _action_layout(self)
        for b in (v, c, d):
            lay.addWidget(b)


# ─────────────────────────────────────────────────────────────
#  DIALOG FOOTER  (standard save/cancel bar)
# ─────────────────────────────────────────────────────────────

class Footer(QWidget):
    """
    Pre-built dialog footer with common button presets.

    Presets:
        "save_cancel"     → [Cancel]  [Save]
        "confirm_cancel"  → [Cancel]  [Confirm]
        "delete_cancel"   → [Cancel]  [Delete]
        "wizard"          → [Cancel]  [Previous]  [Next]
        "wizard_finish"   → [Cancel]  [Previous]  [Finish]
        "close"           → [Close]

    Signals:
        save, cancel, confirm, delete, next_, prev
    """

    save    = pyqtSignal()
    cancel  = pyqtSignal()
    confirm = pyqtSignal()
    delete  = pyqtSignal()
    next_   = pyqtSignal()
    prev    = pyqtSignal()

    def __init__(self, preset: str = "save_cancel", parent=None):
        super().__init__(parent)
        self.setFixedHeight(60)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(20, 10, 20, 10)
        lay.setSpacing(8)
        lay.addStretch()

        def _btn(label, icon, style, outline=False):
            return Btn(label, icon, style, outline, parent=self)

        if preset == "save_cancel":
            c = _btn("Cancel", "fa5s.times", "secondary")
            s = _btn("Save",   "fa5s.save",  "primary")
            c.clicked.connect(self.cancel)
            s.clicked.connect(self.save)
            lay.addWidget(c); lay.addWidget(s)

        elif preset == "confirm_cancel":
            c  = _btn("Cancel",  "fa5s.times", "secondary")
            cf = _btn("Confirm", "fa5s.check", "primary")
            c.clicked.connect(self.cancel)
            cf.clicked.connect(self.confirm)
            lay.addWidget(c); lay.addWidget(cf)

        elif preset == "delete_cancel":
            c = _btn("Cancel", "fa5s.times",     "secondary")
            d = _btn("Delete", "fa5s.trash-alt", "danger")
            c.clicked.connect(self.cancel)
            d.clicked.connect(self.delete)
            lay.addWidget(c); lay.addWidget(d)

        elif preset == "wizard":
            c = _btn("Cancel",   "fa5s.times",       "secondary")
            p = _btn("Previous", "fa5s.arrow-left",  "secondary")
            n = _btn("Next",     "fa5s.arrow-right", "primary")
            c.clicked.connect(self.cancel)
            p.clicked.connect(self.prev)
            n.clicked.connect(self.next_)
            lay.addWidget(c); lay.addWidget(p); lay.addWidget(n)

        elif preset == "wizard_finish":
            c  = _btn("Cancel",   "fa5s.times",      "secondary")
            p  = _btn("Previous", "fa5s.arrow-left", "secondary")
            fi = _btn("Finish",   "fa5s.check",      "success")
            c.clicked.connect(self.cancel)
            p.clicked.connect(self.prev)
            fi.clicked.connect(self.confirm)
            lay.addWidget(c); lay.addWidget(p); lay.addWidget(fi)

        elif preset == "close":
            cl = _btn("Close", "fa5s.times", "secondary")
            cl.clicked.connect(self.cancel)
            lay.addWidget(cl)


# ─────────────────────────────────────────────────────────────
#  COMMON STANDALONE BUTTONS  (convenience shortcuts)
# ─────────────────────────────────────────────────────────────

# -- Page header actions --
def btn_new_reservation(): return Btn("New Reservation",  "fa5s.calendar-plus", "primary",   size=38)
def btn_add_client():      return Btn("Add Client",       "fa5s.user-plus",     "primary",   size=38)
def btn_add_series():      return Btn("New Series",       "fa5s.plus-circle",   "primary",   size=38)
def btn_add_piece():       return Btn("Add Piece",        "fa5s.plus",          "primary",   size=38)
def btn_record_payment():  return Btn("Record Payment",   "fa5s.dollar-sign",   "success",   size=38)
def btn_backup():          return Btn("Backup Now",       "fa5s.save",          "secondary", size=38)
def btn_add_expense():     return Btn("Add Expense",      "fa5s.minus-circle",  "danger",    size=38)

# -- Detail page actions --
def btn_check_in():    return Btn("Check In",           "fa5s.sign-in-alt",  "success")
def btn_check_out():   return Btn("Check Out",          "fa5s.sign-out-alt", "success")
def btn_extend():      return Btn("Extend",             "fa5s.calendar-plus","warning")
def btn_cancel_res():  return Btn("Cancel Reservation", "fa5s.ban",          "danger",  outline=True)
def btn_refund():      return Btn("Refund",             "fa5s.undo",         "danger",  outline=True)
def btn_export_pdf():  return Btn("Export PDF",         "fa5s.file-pdf",     "primary")
def btn_export_csv():  return Btn("Export CSV",         "fa5s.file-csv",     "secondary")
def btn_print():       return Btn("Print",              "fa5s.print",        "secondary")
def btn_restore():     return Btn("Restore Backup",     "fa5s.folder-open",  "warning")
def btn_save_settings(): return Btn("Save Settings",   "fa5s.save",         "primary")