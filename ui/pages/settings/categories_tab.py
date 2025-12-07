from PyQt5.QtWidgets import (
    QVBoxLayout,
    QHBoxLayout,
    QTableWidgetItem,
    QPushButton,
    QWidget,
    QDialog,
)
import qtawesome as qta
from ui.components.modern import ModernButton
from ui.widgets.modern_table import ModernTableWidget
from ui.dialogs.add_category_dialog import AddCategoryDialog
from ui.dialogs.confirmation_dialog import ConfirmationDialog
from .base_tab import BaseSettingsTab


class CategoriesTab(BaseSettingsTab):
    def __init__(self, order_repo):
        super().__init__()
        self.order_repo = order_repo
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        # Controls
        controls = QHBoxLayout()
        btn_add = ModernButton(
            " إضافة فئة جديدة ", icon_name="fa5s.plus", btn_type="success"
        )
        btn_add.clicked.connect(self.add_category_dialog)
        controls.addWidget(btn_add)
        controls.addStretch()
        layout.addLayout(controls)

        # Table
        self.cat_table = ModernTableWidget(table_id="Settings_Categories")
        self.cat_table.set_columns(
            [
                "اسم الفئة",
                "تصوير أنسة",
                "سعر الأنسة",
                "تبويب حجوزات",
                "تفاصيل المناسبة",
                "بطاقة زفاف",
                "بطاقة فيديو",
                "إجراءات",
            ]
        )
        layout.addWidget(self.cat_table)

        self.load_categories()

    def load_categories(self):
        self.cat_table.setRowCount(0)
        categories = self.order_repo.get_all_categories()
        for i, cat in enumerate(categories):
            self.cat_table.insertRow(i)
            self.cat_table.setItem(i, 0, QTableWidgetItem(cat.name))
            self.cat_table.setItem(
                i, 1, QTableWidgetItem("نعم" if cat.has_female_photographer else "لا")
            )
            self.cat_table.setItem(
                i, 2, QTableWidgetItem(str(cat.female_photographer_price))
            )
            self.cat_table.setItem(
                i, 3, QTableWidgetItem("نعم" if cat.show_in_bookings_tab else "لا")
            )

            req_info = "لا"
            if cat.requires_wedding_info:
                req_info = "فيديو"
            elif cat.requires_event_date:
                req_info = "صور"
            self.cat_table.setItem(i, 4, QTableWidgetItem(req_info))

            self.cat_table.setItem(
                i, 5, QTableWidgetItem("نعم" if cat.show_in_wedding_card else "-")
            )
            self.cat_table.setItem(
                i, 6, QTableWidgetItem("نعم" if cat.show_in_video_card else "-")
            )

            # Actions
            actions_widget = QWidget()
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(0, 0, 0, 0)

            btn_edit = QPushButton()
            btn_edit.setIcon(qta.icon("fa5s.edit", color="#2980b9"))
            btn_edit.setFlat(True)
            btn_edit.clicked.connect(lambda _, cid=cat.id: self.edit_category(cid))
            actions_layout.addWidget(btn_edit)

            btn_del = QPushButton()
            btn_del.setIcon(qta.icon("fa5s.trash-alt", color="#c0392b"))
            btn_del.setFlat(True)
            btn_del.clicked.connect(lambda _, cid=cat.id: self.delete_category(cid))
            actions_layout.addWidget(btn_del)

            self.cat_table.setCellWidget(i, 7, actions_widget)

    def add_category_dialog(self):
        dialog = AddCategoryDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.category_data
            if self.order_repo.add_category(
                data["name"],
                data["has_female_photographer"],
                data["female_photographer_price"],
                data["show_in_bookings_tab"],
                data["requires_wedding_info"],
                data["requires_event_date"],
                data["show_in_wedding_card"],
                data["show_in_video_card"],
            ):
                self.load_categories()
                self.show_toast("تم", "تمت الإضافة بنجاح", "SUCCESS")
            else:
                self.show_toast("خطأ", "فشل الحفظ", "ERROR")

    def edit_category(self, cid):
        # Find category object
        cats = self.order_repo.get_all_categories()
        cat = next((c for c in cats if c.id == cid), None)
        if not cat:
            return

        dialog = AddCategoryDialog(self, category=cat)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.category_data
            if self.order_repo.update_category(
                cid,
                data["name"],
                data["has_female_photographer"],
                data["female_photographer_price"],
                data["show_in_bookings_tab"],
                data["requires_wedding_info"],
                data["requires_event_date"],
                data["show_in_wedding_card"],
                data["show_in_video_card"],
            ):
                self.load_categories()
                self.show_toast("تم", "تم التعديل بنجاح", "SUCCESS")
            else:
                self.show_toast("خطأ", "فشل التعديل", "ERROR")

    def delete_category(self, cid):
        if ConfirmationDialog("تأكيد", "حذف الفئة؟", self).exec_() == QDialog.Accepted:
            success, msg = self.order_repo.delete_category(cid)
            if success:
                self.load_categories()
                self.show_toast("تم", msg, "SUCCESS")
            else:
                self.show_toast("خطأ", msg, "ERROR")
