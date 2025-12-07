from PyQt5.QtWidgets import QLabel, QComboBox
from PyQt5.QtCore import QDate
from .modern_dialog import ModernDialog
from ..styles import COLORS
from ..components.modern import ModernDateEdit


class AddExpenseDialog(ModernDialog):
    def __init__(self, parent=None, initial_date=None):
        super().__init__("تسجيل مصروف جديد", parent, height=500)
        self.cat_text = ""
        self.amount_val = 0.0
        self.desc_text = ""
        self.date_val = None
        self.initial_date = initial_date

        self.body_layout.addWidget(QLabel("البند:"))
        self.combo_cat = QComboBox()
        self.combo_cat.addItems(["نثريات", "فواتير", "بضائع", "معمل"])
        self.combo_cat.setStyleSheet(
            f"border: 1px solid {COLORS['border']}; padding: 10px; border-radius: 5px;"
        )
        self.body_layout.addWidget(self.combo_cat)

        # Date Field
        self.body_layout.addWidget(QLabel("التاريخ:"))
        self.date_edit = ModernDateEdit()
        if self.initial_date:
            self.date_edit.setDate(self.initial_date)
        else:
            self.date_edit.setDate(QDate.currentDate())
        self.body_layout.addWidget(self.date_edit)

        c1, self.inp_amount = self.create_input("المبلغ", "fa5s.coins", is_number=True)
        c2, self.inp_desc = self.create_input("التفاصيل (اختياري)", "fa5s.sticky-note")

        self.body_layout.addWidget(QLabel("المبلغ:"))
        self.body_layout.addWidget(c1)
        self.body_layout.addWidget(QLabel("التفاصيل:"))
        self.body_layout.addWidget(c2)
        self.body_layout.addStretch()

        self.add_footer_buttons("تسجيل المصروف", self.save_data)

    def save_data(self):
        if self.inp_amount.value() <= 0:
            self.show_toast("تنبيه", "يرجى إدخال مبلغ صحيح", "WARNING")
            return
        self.cat_text = self.combo_cat.currentText()
        self.amount_val = self.inp_amount.value()
        self.desc_text = self.inp_desc.text()
        self.date_val = self.date_edit.date().toPyDate()
        self.accept()
