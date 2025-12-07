from PyQt5.QtWidgets import QLabel, QTreeWidget, QTreeWidgetItem, QCheckBox
from PyQt5.QtCore import Qt
from .modern_dialog import ModernDialog
from ..styles import COLORS


class AddUserDialog(ModernDialog):
    def __init__(self, parent=None):
        super().__init__("إضافة مستخدم جديد", parent)
        self.name_text = ""
        self.pwd_text = ""
        self.perms_text = ""
        self.init_user_ui()

    def init_user_ui(self):
        # Inputs
        c1, self.inp_name = self.create_input("اسم المستخدم", "fa5s.user")
        c2, self.inp_pwd = self.create_input(
            "كلمة المرور", "fa5s.lock", is_password=True
        )
        self.body_layout.addWidget(c1)
        self.body_layout.addWidget(c2)

        # Permissions
        lbl = QLabel("الصلاحيات:")
        lbl.setStyleSheet(f"color: {COLORS['primary']}; font-weight: bold;")
        self.body_layout.addWidget(lbl)

        self.perm_tree = QTreeWidget()
        self.perm_tree.setHeaderHidden(True)
        self.perm_tree.setStyleSheet(
            f"border: 1px solid {COLORS['border']}; border-radius: 8px; padding: 5px;"
        )
        self.body_layout.addWidget(self.perm_tree)
        self.populate_tree()

        self.chk_admin = QCheckBox("مدير كامل (كل الصلاحيات)")
        self.chk_admin.setStyleSheet("font-weight: bold; margin-top: 5px;")
        self.chk_admin.stateChanged.connect(self.toggle_all_perms)
        self.body_layout.addWidget(self.chk_admin)

        self.add_footer_buttons("حفظ البيانات", self.save_data)

    def populate_tree(self):
        structure = {
            "new_booking": ("حجز جديد", []),
            "orders": (
                "سجل المعاملات",
                [
                    ("orders.view", "عرض"),
                    ("orders.edit", "تعديل"),
                    ("orders.delete", "حذف"),
                ],
            ),
            "review": ("المراجعة", []),
            "employees": (
                "إدارة الموظفين",
                [
                    ("employees.attendance", "سجل الحضور"),
                    ("employees.management", "الإدارة والرواتب"),
                ],
            ),
            "finance": (
                "المالية",
                [
                    ("finance.view", "عرض التقارير"),
                    ("finance.add", "إضافة مصروف"),
                    ("finance.edit", "تعديل/حذف"),
                ],
            ),
            "settings": ("الإعدادات", []),
        }
        self.tree_items = {}
        for key, (label, children) in structure.items():
            parent = QTreeWidgetItem(self.perm_tree)
            parent.setText(0, label)
            parent.setFlags(parent.flags() | Qt.ItemIsUserCheckable)
            parent.setCheckState(0, Qt.Unchecked)
            self.tree_items[key] = parent
            for ck, cl in children:
                child = QTreeWidgetItem(parent)
                child.setText(0, cl)
                child.setFlags(child.flags() | Qt.ItemIsUserCheckable)
                child.setCheckState(0, Qt.Unchecked)
                self.tree_items[ck] = child
        self.perm_tree.itemChanged.connect(
            lambda i, c: [
                i.child(x).setCheckState(0, i.checkState(0))
                for x in range(i.childCount())
            ]
        )

    def toggle_all_perms(self, state):
        root = self.perm_tree.invisibleRootItem()
        for i in range(root.childCount()):
            item = root.child(i)
            item.setCheckState(0, state)
            item.setDisabled(state == Qt.Checked)

    def save_data(self):
        if not self.inp_name.text() or not self.inp_pwd.text():
            self.show_toast("تنبيه", "يرجى إدخال البيانات كاملة", "WARNING")
            return
        self.name_text = self.inp_name.text()
        self.pwd_text = self.inp_pwd.text()
        if self.chk_admin.isChecked():
            self.perms_text = "all"
        else:
            sel = []
            root = self.perm_tree.invisibleRootItem()
            for i in range(root.childCount()):
                p = root.child(i)
                pk = [k for k, v in self.tree_items.items() if v == p][0]
                if p.checkState(0) == Qt.Checked:
                    sel.append(pk)
                for j in range(p.childCount()):
                    c = p.child(j)
                    if c.checkState(0) == Qt.Checked:
                        sel.append([k for k, v in self.tree_items.items() if v == c][0])
            self.perms_text = ",".join(sel) + ",home" if sel else ""
        self.accept()
