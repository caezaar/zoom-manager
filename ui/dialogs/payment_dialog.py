from PyQt5.QtWidgets import (
    QVBoxLayout,
    QLabel,
    QTextEdit,
)
from PyQt5.QtCore import QDate
from .modern_dialog import ModernDialog
from ..components.modern import ModernDateEdit, ModernLineEdit
from ..styles import COLORS


class PaymentDialog(ModernDialog):
    def __init__(self, remaining_amount, parent=None, initial_date=None):
        super().__init__("تسجيل دفعة / سداد", parent, width=400, height=350)
        self.remaining = remaining_amount
        self.initial_date = initial_date
        self.amount = 0
        self.date = None
        self.notes = ""

        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(10, 10, 10, 10)

        # Amount
        lbl_amount = QLabel(f"المبلغ (المتبقي: {int(self.remaining)})")
        lbl_amount.setStyleSheet("font-weight: bold; font-size: 14px;")
        self.txt_amount = ModernLineEdit()
        self.txt_amount.setPlaceholderText("أدخل المبلغ...")
        self.txt_amount.setText(str(int(self.remaining)))  # Default to full remaining
        layout.addWidget(lbl_amount)
        layout.addWidget(self.txt_amount)

        # Date
        lbl_date = QLabel("تاريخ الدفع")
        lbl_date.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(lbl_date)
        self.date_edit = ModernDateEdit()
        if self.initial_date:
            self.date_edit.setDate(self.initial_date)
        else:
            self.date_edit.setDate(QDate.currentDate())
        layout.addWidget(self.date_edit)

        # Notes
        lbl_notes = QLabel("ملاحظات (اختياري)")
        lbl_notes.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(lbl_notes)
        self.txt_notes = QTextEdit()
        self.txt_notes.setPlaceholderText("أي تفاصيل إضافية...")
        self.txt_notes.setFixedHeight(80)
        self.txt_notes.setStyleSheet(
            f"""
            QTextEdit {{
                border: 1px solid {COLORS['border']};
                border-radius: 8px;
                padding: 8px;
                font-family: 'Segoe UI';
                font-size: 14px;
                background-color: white;
            }}
            QTextEdit:focus {{
                border: 2px solid {COLORS['primary']};
            }}
        """
        )
        layout.addWidget(self.txt_notes)

        self.body_layout.addLayout(layout)

        # Actions
        self.add_footer_buttons(save_text="حفظ", save_callback=self.validate_and_accept)

    def validate_and_accept(self):
        try:
            val = float(self.txt_amount.text())
            if val <= 0:
                return

            self.amount = val
            self.date = self.date_edit.date().toPyDate()
            self.notes = self.txt_notes.toPlainText()
            self.accept()
        except ValueError:
            pass
