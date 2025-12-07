from PyQt5.QtWidgets import (
    QVBoxLayout,
    QHBoxLayout,
    QTableWidgetItem,
    QPushButton,
    QWidget,
    QDialog,
)
from PyQt5.QtCore import Qt
import qtawesome as qta
from ui.components.modern import ModernButton
from ui.widgets.modern_table import ModernTableWidget
from ui.dialogs import AddUserDialog, EditUserDialog
from ui.dialogs.confirmation_dialog import ConfirmationDialog
from .base_tab import BaseSettingsTab


class UsersTab(BaseSettingsTab):
    def __init__(self, auth_repo):
        super().__init__()
        self.auth_repo = auth_repo
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        # Controls
        controls = QHBoxLayout()
        btn_add = ModernButton(
            " إضافة مستخدم جديد ", icon_name="fa5s.user-plus", btn_type="primary"
        )
        btn_add.clicked.connect(self.add_user_dialog)
        controls.addWidget(btn_add)
        controls.addStretch()
        layout.addLayout(controls)

        # Table
        self.usr_table = ModernTableWidget(table_id="Settings_Users")
        self.usr_table.set_columns(["اسم المستخدم", "الصلاحيات", "إجراءات"])
        layout.addWidget(self.usr_table)

    def load_users(self):
        self.usr_table.setRowCount(0)
        users = self.auth_repo.get_system_users()
        for i, usr in enumerate(users):
            self.usr_table.insertRow(i)
            self.usr_table.setItem(i, 0, QTableWidgetItem(usr.username))

            if usr.permissions == "all":
                perm_text = "مدير كامل"
            else:
                perms = usr.permissions.split(",")
                main_sections = {p.split(".")[0] for p in perms if p}
                perm_map = {
                    "new_booking": "حجز",
                    "orders": "معاملات",
                    "review": "مراجعة",
                    "employees": "موظفين",
                    "finance": "مالية",
                    "settings": "إعدادات",
                }
                display = [perm_map.get(s, s) for s in main_sections]
                perm_text = ", ".join(display)

            self.usr_table.setItem(i, 1, QTableWidgetItem(perm_text))

            # Actions Widget
            actions_widget = QWidget()
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(0, 0, 0, 0)
            actions_layout.setSpacing(10)
            actions_layout.setAlignment(Qt.AlignCenter)

            # Edit Button
            btn_edit = QPushButton()
            btn_edit.setIcon(qta.icon("fa5s.edit", color="#2980b9"))
            btn_edit.setToolTip("تعديل المستخدم")
            btn_edit.setFixedSize(30, 30)
            btn_edit.setStyleSheet(
                """
                QPushButton { background: transparent; border: none; border-radius: 4px; }
                QPushButton:hover { background: #e1f5fe; }
            """
            )
            btn_edit.setCursor(Qt.PointingHandCursor)
            btn_edit.clicked.connect(lambda _, uid=usr.id: self.edit_user(uid))
            actions_layout.addWidget(btn_edit)

            # Delete Button (Only if not admin)
            if usr.id != 1:
                btn_del = QPushButton()
                btn_del.setIcon(qta.icon("fa5s.trash-alt", color="#c0392b"))
                btn_del.setToolTip("حذف المستخدم")
                btn_del.setFixedSize(30, 30)
                btn_del.setStyleSheet(
                    """
                    QPushButton { background: transparent; border: none; border-radius: 4px; }
                    QPushButton:hover { background: #ffebee; }
                """
                )
                btn_del.setCursor(Qt.PointingHandCursor)
                btn_del.clicked.connect(lambda _, uid=usr.id: self.delete_user(uid))
                actions_layout.addWidget(btn_del)

            self.usr_table.setCellWidget(i, 2, actions_widget)

    def edit_user(self, uid):
        # Get user object
        user = self.auth_repo.get_user_by_id(uid)
        if not user:
            return

        dialog = EditUserDialog(self, user)
        if dialog.exec_() == QDialog.Accepted:
            new_pwd = dialog.new_password
            new_perms = dialog.new_permissions

            if self.auth_repo.update_system_user(uid, new_pwd, new_perms):
                self.load_users()
                self.show_toast("تم", "تم تعديل بيانات المستخدم بنجاح", "SUCCESS")
            else:
                self.show_toast("خطأ", "فشل تعديل البيانات", "ERROR")

    def delete_user(self, uid):
        reply = ConfirmationDialog(
            "تأكيد الحذف", "هل أنت متأكد من حذف هذا المستخدم؟", self
        )
        if reply.exec_() == QDialog.Accepted:
            if self.auth_repo.delete_system_user(uid):
                self.load_users()
                self.show_toast("تم", "تم حذف المستخدم بنجاح", "SUCCESS")
            else:
                self.show_toast(
                    "خطأ", "فشل حذف المستخدم (لا يمكن حذف المدير الرئيسي)", "ERROR"
                )

    def add_user_dialog(self):
        dialog = AddUserDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            name = dialog.name_text
            pwd = dialog.pwd_text
            perms = dialog.perms_text

            if self.auth_repo.create_system_user(name, pwd, perms):
                self.load_users()
                self.show_toast("تم", "تمت الإضافة بنجاح", "SUCCESS")
            else:
                self.show_toast("خطأ", "فشل الحفظ", "ERROR")
