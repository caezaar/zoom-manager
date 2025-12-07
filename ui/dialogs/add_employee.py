from PyQt5.QtWidgets import QLabel, QComboBox, QMessageBox
from .modern_dialog import ModernDialog
from ..styles import COLORS


class AddEmployeeDialog(ModernDialog):
    def __init__(self, parent=None):
        super().__init__("إضافة موظف جديد", parent, height=500)
        self.emp_name = ""
        self.emp_rate = 0.0
        self.emp_day = ""

        c1, self.inp_name = self.create_input("اسم الموظف", "fa5s.user-tie")
        c2, self.inp_rate = self.create_input(
            "اليومية", "fa5s.money-bill-wave", is_number=True
        )

        self.body_layout.addWidget(QLabel("الاسم:"))
        self.body_layout.addWidget(c1)
        self.body_layout.addWidget(QLabel("اليومية:"))
        self.body_layout.addWidget(c2)

        self.body_layout.addWidget(QLabel("يوم الإجازة:"))
        self.combo_day = QComboBox()
        self.combo_day.addItems(
            ["الجمعة", "السبت", "الأحد", "الاثنين", "الثلاثاء", "الأربعاء", "الخميس"]
        )
        self.combo_day.setStyleSheet(
            f"border: 1px solid {COLORS['border']}; padding: 10px; border-radius: 5px;"
        )
        self.body_layout.addWidget(self.combo_day)
        self.body_layout.addStretch()

        self.add_footer_buttons("حفظ الموظف", self.save_data)

    def save_data(self):
        if not self.inp_name.text():
            QMessageBox.warning(self, "تنبيه", "يرجى إدخال الاسم")
            return
        self.emp_name = self.inp_name.text()
        self.emp_rate = self.inp_rate.value()
        days_map = {
            "الجمعة": "Friday",
            "السبت": "Saturday",
            "الأحد": "Sunday",
            "الاثنين": "Monday",
            "الثلاثاء": "Tuesday",
            "الأربعاء": "Wednesday",
            "الخميس": "Thursday",
        }
        self.emp_day = days_map.get(self.combo_day.currentText(), "Friday")
        self.accept()
