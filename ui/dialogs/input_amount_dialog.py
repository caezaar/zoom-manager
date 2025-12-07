from PyQt5.QtWidgets import QLabel
from .modern_dialog import ModernDialog
from ..styles import COLORS


class InputAmountDialog(ModernDialog):
    def __init__(self, title, label_text, current_val=0.0, parent=None):
        super().__init__(title, parent, height=250)

        self.amount_value = 0.0

        if current_val > 0:
            lbl_curr = QLabel(f"القيمة الحالية: {current_val}")
            lbl_curr.setStyleSheet(
                f"color: {COLORS['text_light']}; margin-bottom: 10px;"
            )
            self.body_layout.addWidget(lbl_curr)

        c1, self.inp_amount = self.create_input(
            label_text, "fa5s.coins", is_number=True
        )
        self.body_layout.addWidget(QLabel(label_text))
        self.body_layout.addWidget(c1)
        self.body_layout.addStretch()

        self.add_footer_buttons("تأكيد", self.save_data)

    def save_data(self):
        self.amount_value = self.inp_amount.value()
        self.accept()
