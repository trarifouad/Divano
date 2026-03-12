from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QDoubleSpinBox, QComboBox, QTextEdit, QPushButton
)
from PyQt6.QtCore import Qt
from ui.widgets.action_buttons import Btn

class PaymentDialog(QDialog):
    def __init__(self, reservation_id: int, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Record Payment")
        self.setFixedWidth(400)
        self.setObjectName("dialog")
        
        self.res_id = reservation_id
        self._build_ui()
        
    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(16)
        
        title = QLabel("Record New Payment")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1C2C55;")
        root.addWidget(title)
        
        # Amount
        root.addWidget(QLabel("Amount (DZD)"))
        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(0, 999999)
        self.amount_spin.setDecimals(0)
        self.amount_spin.setFixedHeight(40)
        root.addWidget(self.amount_spin)
        
        # Method
        root.addWidget(QLabel("Payment Method"))
        self.method_combo = QComboBox()
        self.method_combo.addItems(["Cash", "Mobile"])
        self.method_combo.setFixedHeight(40)
        root.addWidget(self.method_combo)
        
        # Notes
        root.addWidget(QLabel("Notes (Optional)"))
        self.notes_edit = QTextEdit()
        self.notes_edit.setPlaceholderText("Any additional info...")
        self.notes_edit.setFixedHeight(80)
        root.addWidget(self.notes_edit)
        
        # Actions
        btns = QHBoxLayout()
        btns.addStretch()
        cancel = Btn("Cancel", "", "secondary", size=36)
        save = Btn("Save Payment", "fa5s.check", "primary", size=36)
        
        cancel.clicked.connect(self.reject)
        save.clicked.connect(self.accept)
        
        btns.addWidget(cancel)
        btns.addWidget(save)
        root.addLayout(btns)
        
    def get_data(self) -> dict:
        return {
            "amount": float(self.amount_spin.value()),
            "payment_method": self.method_combo.currentText().lower(),
            "notes": self.notes_edit.toPlainText().strip()
        }
