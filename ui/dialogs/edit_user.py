from PyQt5.QtWidgets import (
    QVBoxLayout,
    QLabel,
    QLineEdit,
    QCheckBox,
    QGridLayout,
    QGroupBox,
)
from .modern_dialog import ModernDialog


class EditUserDialog(ModernDialog):
    def __init__(self, parent, user_data):
        super().__init__("تعديل بيانات المستخدم", parent)
        self.user_data = user_data
        self.init_ui()
        self.load_data()

    def init_ui(self):
        # Body Layout
        layout = QVBoxLayout()
        layout.setSpacing(15)

        # Username (Read-only)
        self.txt_username = QLineEdit()
        self.txt_username.setPlaceholderText("اسم المستخدم")
        self.txt_username.setReadOnly(True)
        self.txt_username.setStyleSheet("background: #f0f0f0; color: #555;")
        layout.addWidget(QLabel("اسم المستخدم:"))
        layout.addWidget(self.txt_username)

        # Password (Optional)
        self.txt_password = QLineEdit()
        self.txt_password.setPlaceholderText(
            "كلمة المرور الجديدة (اتركه فارغاً لعدم التغيير)"
        )
        self.txt_password.setEchoMode(QLineEdit.Password)
        layout.addWidget(QLabel("كلمة المرور:"))
        layout.addWidget(self.txt_password)

        # Permissions
        perm_group = QGroupBox("الصلاحيات")
        perm_layout = QGridLayout()

        self.perms = {
            "new_booking": "حجز جديد",
            "orders": "المعاملات",
            "review": "المراجعة",
            "employees": "الموظفين",
            "finance": "المالية",
            "settings": "الإعدادات",
        }

        self.chk_perms = {}
        row, col = 0, 0
        for key, label in self.perms.items():
            chk = QCheckBox(label)
            self.chk_perms[key] = chk
            perm_layout.addWidget(chk, row, col)
            col += 1
            if col > 2:
                col = 0
                row += 1

        perm_group.setLayout(perm_layout)
        layout.addWidget(perm_group)

        self.body_layout.addLayout(layout)

        # Footer Buttons
        self.add_footer_buttons("حفظ التعديلات", self.save_user)

    def load_data(self):
        self.txt_username.setText(self.user_data.username)

        if self.user_data.permissions == "all":
            for chk in self.chk_perms.values():
                chk.setChecked(True)
        else:
            user_perms = self.user_data.permissions.split(",")
            for key, chk in self.chk_perms.items():
                if key in user_perms:
                    chk.setChecked(True)

    def save_user(self):
        new_pwd = self.txt_password.text()

        selected_perms = []
        for key, chk in self.chk_perms.items():
            if chk.isChecked():
                selected_perms.append(key)

        perms_str = ",".join(selected_perms)
        if not perms_str:
            perms_str = "none"

        # Check if all selected (for admin convenience)
        if len(selected_perms) == len(self.perms):
            perms_str = "all"

        self.new_password = new_pwd if new_pwd else None
        self.new_permissions = perms_str

        self.accept()
