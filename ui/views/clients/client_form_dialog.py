"""
client_form_dialog.py
---------------------
Add / Edit client dialog — extends _BaseFormDialog.

Fields:
  Card 1 — Basic Info:
    • Full Name  (required)
    • Phone      (required, +213 prefix, Algerian format validated)
  Card 2 — Additional:
    • Notes      (optional textarea)

Phone validation:  ^+213[567][0-9]{8}$
On save emits  saved(dict)  with the client data.
"""

from __future__ import annotations

import re

from PyQt6.QtWidgets import QVBoxLayout, QHBoxLayout, QLabel, QMessageBox
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from ui.views.inventory.inventory_forms import (
    _BaseFormDialog, _label, _section_title, _divider,
)
from ui.views.api_client import ApiClient 


# ── Phone regex ─────────────────────────────────────────────────────────────
_PHONE_RE = re.compile(r"^\+213[567]\d{8}$")

ERROR = "#DC3545"
SUCCESS = "#28A745"


class ClientFormDialog(_BaseFormDialog):
    """
    Add / Edit Client form.

    Emits ``saved(dict)`` on accept with keys:
        id, full_name, phone, notes
    """

    def __init__(self, parent=None, refresher=None):
        self._edit_id: int | None = None
        self._refresher = refresher
        super().__init__(
            title="New Client",
            subtitle="Add a new client to the system",
            icon="fa5s.user-plus",
            width=520,
            parent=parent,
        )

    # ────────────────────────────────────────────────────────────
    #  FORM BUILDER
    # ────────────────────────────────────────────────────────────

    def _build_form(self):
        # ── Card 1: Basic Info ───────────────────────────────────
        card, inner = self._card()
        inner.addWidget(_section_title("Basic Information"))
        inner.addWidget(_divider())

        # Full Name
        inner.addWidget(_label("Full Name", required=True))
        self._name = self._line("e.g. Ahmed Ben Ali")
        self._name.setMinimumWidth(400)
        self._name.setObjectName("form_input")
        inner.addWidget(self._name)

        # Phone Number
        inner.addWidget(_label("Phone Number", required=True))

        phone_row = QHBoxLayout()
        phone_row.setSpacing(0)

        # Prefix badge
        prefix = QLabel("+213")
        prefix.setFixedSize(56, 40)
        prefix.setAlignment(Qt.AlignmentFlag.AlignCenter)
        prefix.setFont(QFont("Poppins", 12, QFont.Weight.Bold))
        prefix.setStyleSheet("""
            QLabel {
                background: #E9ECEF;
                color: #495057;
                border: 1px solid #DEE2E6;
                border-right: none;
                border-top-left-radius: 8px;
                border-bottom-left-radius: 8px;
            }
        """)

        self._phone = self._line("5 XX XX XX XX")
        self._phone.setMaxLength(13)  # allow spaces: "5 55 12 34 56"
        self._phone.setMinimumWidth(330)
        self._phone.setObjectName("form_input")
        self._phone.textChanged.connect(self._on_phone_changed)
        self._phone.setStyleSheet("""
            QLineEdit {
                border-top-left-radius: 0px;
                border-bottom-left-radius: 0px;
            }
        """)

        phone_row.addWidget(prefix)
        phone_row.addWidget(self._phone, 1)
        inner.addLayout(phone_row)

        # Phone hint
        self._phone_hint = QLabel("Format: 5/6/7 XX XX XX XX")
        self._phone_hint.setFont(QFont("Poppins", 10))
        self._phone_hint.setStyleSheet("color: #6C757D; background: transparent;")
        inner.addWidget(self._phone_hint)

        self._body.addWidget(card)

        # ── Card 2: Additional ───────────────────────────────────
        card2, inner2 = self._card()
        inner2.addWidget(_section_title("Additional Information"))
        inner2.addWidget(_divider())

        inner2.addWidget(_label("Notes"))
        self._notes = self._textarea("Any relevant notes about this client…")
        self._notes.setMinimumWidth(400)
        self._notes.setObjectName("form_textarea")
        inner2.addWidget(self._notes)

        self._body.addWidget(card2)

    # ────────────────────────────────────────────────────────────
    #  PHONE VALIDATION
    # ────────────────────────────────────────────────────────────

    def _on_phone_changed(self, text: str):
        """Real-time phone validation feedback."""
        if not text.strip():
            self._phone_hint.setText("Format: 5/6/7 XX XX XX XX")
            self._phone_hint.setStyleSheet("color: #6C757D; background: transparent;")
            self._phone.setStyleSheet(
                "QLineEdit { border-top-left-radius: 0; border-bottom-left-radius: 0; }"
            )
            return

        phone = self._normalize_phone()
        if _PHONE_RE.match(phone):
            self._phone_hint.setText(f"✓ Valid: {phone}")
            self._phone_hint.setStyleSheet(f"color: {SUCCESS}; background: transparent;")
            self._phone.setStyleSheet(
                "QLineEdit { border: 1px solid #28A745; border-top-left-radius: 0; border-bottom-left-radius: 0; }"
            )
        else:
            self._phone_hint.setText("Invalid format — must be +213 5/6/7 XX XX XX XX")
            self._phone_hint.setStyleSheet(f"color: {ERROR}; background: transparent;")
            self._phone.setStyleSheet(
                "QLineEdit { border: 1px solid #DC3545; border-top-left-radius: 0; border-bottom-left-radius: 0; }"
            )

    def _normalize_phone(self) -> str:
        """Strip spaces, prepend +213 if needed, return raw format."""
        raw = self._phone.text().strip().replace(" ", "").replace("-", "")
        
        # If empty, return empty
        if not raw:
            return ""
        
        # Remove any existing +213 prefix and add it back
        raw = raw.lstrip("+213")
        return "+213" + raw

    def _validate_phone(self) -> bool:
        """Validate phone format. Show error if invalid. Return True if valid."""
        phone_input = self._phone.text().strip()
        
        # Check if empty
        if not phone_input:
            self._phone_hint.setText("⚠ Phone number is required")
            self._phone_hint.setStyleSheet(f"color: {ERROR}; background: transparent;")
            self._phone.setStyleSheet(
                "QLineEdit { border: 1px solid #DC3545; border-top-left-radius: 0; border-bottom-left-radius: 0; }"
            )
            return False
        
        # Check format
        phone = self._normalize_phone()
        if not _PHONE_RE.match(phone):
            self._phone_hint.setText("⚠ Invalid format — must be +213 5/6/7 XX XX XX XX")
            self._phone_hint.setStyleSheet(f"color: {ERROR}; background: transparent;")
            self._phone.setStyleSheet(
                "QLineEdit { border: 1px solid #DC3545; border-top-left-radius: 0; border-bottom-left-radius: 0; }"
            )
            return False
        
        # Valid
        self._phone_hint.setText(f"✓ Valid: {phone}")
        self._phone_hint.setStyleSheet(f"color: {SUCCESS}; background: transparent;")
        self._phone.setStyleSheet(
            "QLineEdit { border: 1px solid #28A745; border-top-left-radius: 0; border-bottom-left-radius: 0; }"
        )
        return True

    # ────────────────────────────────────────────────────────────
    #  SAVE & API
    # ────────────────────────────────────────────────────────────

    def _on_save(self):
        """Validate and save the client."""
        ok = True

        # Validate name
        if not self._validate_required(self._name):
            ok = False

        # Validate phone
        if not self._validate_phone():
            ok = False

        if not ok:
            return

        # Build payload
        data = {
            "full_name": self._name.text().strip(),
            "phone": self._normalize_phone(),
            "notes": self._notes.toPlainText().strip(),
        }

        # Save to API
        if self._edit_id:
            self._save_to_api("PUT", f"/clients/{self._edit_id}", data)
        else:
            self._save_to_api("POST", "/clients/", data)

    def _save_to_api(self, method: str, endpoint: str, data: dict):
        """Send to API and handle response."""
        try:
            if not hasattr(self, '_api'):
                self._api = ApiClient()
            if method == "POST":
                self._api.post(endpoint, data, self._on_api_success, self._on_api_error)
            else:  # PUT
                self._api.put(endpoint, data, self._on_api_success, self._on_api_error)
        except Exception as e:
            self._show_error(f"Error saving client: {str(e)}")

    def _on_api_success(self, response):
        self.saved.emit(response)
        if self._refresher:
            self._refresher()
        self.accept()

    def _on_api_error(self, message):
        self._show_error(f"Failed to save client. {message}")

    def _show_error(self, message: str):
        """Display error dialog."""
        QMessageBox.critical(self, "Error", message)

    # ────────────────────────────────────────────────────────────
    #  EDIT MODE
    # ────────────────────────────────────────────────────────────

    def set_data(self, client: dict):
        """Pre-fill fields for edit mode."""
        self._edit_id = client.get("id")

        # Update window title
        self.setWindowTitle("Edit Client")
        
        # Update header labels
        for child in self.findChildren(QLabel):
            if child.objectName() == "form_header_title":
                child.setText("Edit Client")
            elif child.objectName() == "form_header_subtitle":
                child.setText(f"Editing {client.get('full_name', '')}")

        # Fill name field
        self._name.setText(client.get("full_name", ""))

        # Fill phone field (without +213 prefix, with spaces for readability)
        phone = client.get("phone", "")
        if phone.startswith("+213"):
            phone = phone[4:]
        
        # Add spaces for readability: "5 55 12 34 56"
        if len(phone) == 9:
            phone = f"{phone[0]} {phone[1:3]} {phone[3:5]} {phone[5:7]} {phone[7:9]}"
        
        self._phone.setText(phone)

        # Fill notes field
        self._notes.setPlainText(client.get("notes", ""))

    # ────────────────────────────────────────────────────────────
    #  PUBLIC API
    # ────────────────────────────────────────────────────────────

    def get_data(self) -> dict:
        """Return form data (used if needed externally)."""
        return {
            "full_name": self._name.text().strip(),
            "phone": self._normalize_phone(),
            "notes": self._notes.toPlainText().strip(),
        }