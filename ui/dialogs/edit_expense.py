from PyQt5.QtWidgets import QComboBox, QLabel
from .modern_dialog import ModernDialog
from ..styles import COLORS


class EditExpenseDialog(ModernDialog):
    def __init__(self, current_cat, current_amt, current_desc, parent=None):
        super().__init__("تعديل مصروف", parent, height=400)
        self.current_cat = current_cat
        self.current_amt = current_amt
        self.current_desc = current_desc

        self.init_ui()

    def init_ui(self):
        # Category
        self.body_layout.addWidget(QLabel("البند:"))
        self.combo_cat = QComboBox()
        self.combo_cat.addItems(["نثريات", "فواتير", "بضائع", "معمل", "صيانة", "أخرى"])
        self.combo_cat.setCurrentText(self.current_cat)
        self.combo_cat.setStyleSheet(
            f"""
            QComboBox {{
                padding: 10px;
                border: 1px solid {COLORS['border']};
                border-radius: 8px;
                background: #f9f9f9;
            }}
        """
        )
        self.body_layout.addWidget(self.combo_cat)

        # Amount
        self.body_layout.addWidget(QLabel("المبلغ:"))
        self.cont_amt, self.inp_amt = self.create_input(
            "المبلغ", "fa5s.money-bill-wave", is_number=True
        )
        self.inp_amt.setValue(float(self.current_amt))
        self.body_layout.addWidget(self.cont_amt)

        # Description
        self.body_layout.addWidget(QLabel("الوصف:"))
        self.cont_desc, self.inp_desc = self.create_input("الوصف", "fa5s.pen")
        self.inp_desc.setText(self.current_desc)
        self.body_layout.addWidget(self.cont_desc)

        self.body_layout.addStretch()

        self.add_footer_buttons("تحديث", self.accept)

    @property
    def category(self):
        return self.combo_cat.currentText()

    @property
    def amount(self):
        return self.inp_amt.value()

    @property
    def description(self):
        return self.inp_desc.text()
