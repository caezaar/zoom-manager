from PyQt5.QtWidgets import (
    QVBoxLayout,
    QHBoxLayout,
    QTableWidgetItem,
    QWidget,
    QDialog,
)
from ui.components.modern import ModernButton
from ui.widgets.modern_table import ModernTableWidget
from ui.dialogs import AddServiceDialog, GiftManagerDialog
from ui.dialogs.confirmation_dialog import ConfirmationDialog
from .base_tab import BaseSettingsTab


class ServicesTab(BaseSettingsTab):
    def __init__(self, order_repo, gift_service):
        super().__init__()
        self.order_repo = order_repo
        self.gift_service = gift_service
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        # Controls
        controls = QHBoxLayout()
        btn_add = ModernButton(
            " إضافة خدمة جديدة ", icon_name="fa5s.plus", btn_type="success"
        )
        btn_add.clicked.connect(self.add_service_dialog)
        controls.addWidget(btn_add)

        btn_gifts = ModernButton(
            " إدارة الهدايا ", icon_name="fa5s.gift", btn_type="primary"
        )
        btn_gifts.clicked.connect(self.open_gift_manager)
        controls.addWidget(btn_gifts)

        controls.addStretch()
        layout.addLayout(controls)

        # Table
        self.srv_table = ModernTableWidget(table_id="Settings_Services")
        self.srv_table.set_columns(["اسم الخدمة", "السعر", "الفئة", "إجراءات"])
        layout.addWidget(self.srv_table)

        self.load_services()

    def load_services(self):
        self.srv_table.setRowCount(0)
        services = self.order_repo.get_all_services()
        for srv in services:
            row = self.srv_table.rowCount()
            self.srv_table.insertRow(row)

            self.srv_table.setItem(row, 0, QTableWidgetItem(srv.name))
            self.srv_table.setItem(row, 1, QTableWidgetItem(str(int(srv.price))))

            cat_name = srv.category_rel.name if srv.category_rel else "غير مصنف"
            self.srv_table.setItem(row, 2, QTableWidgetItem(cat_name))

            # Actions
            container = QWidget()
            l = QHBoxLayout(container)
            l.setContentsMargins(0, 0, 0, 0)
            l.setSpacing(5)

            btn_del = ModernButton("", icon_name="fa5s.trash", btn_type="danger")
            btn_del.setFixedSize(30, 30)
            btn_del.clicked.connect(lambda _, sid=srv.id: self.delete_service(sid))
            l.addWidget(btn_del)

            self.srv_table.setCellWidget(row, 3, container)

    def open_gift_manager(self):
        GiftManagerDialog(self.gift_service, self).exec_()

    def add_service_dialog(self):
        categories = self.order_repo.get_all_categories()
        if not categories:
            self.show_toast("تنبيه", "يجب إضافة فئات أولاً قبل إضافة الخدمات", "WARNING")
            return

        dialog = AddServiceDialog(categories, self.gift_service, self)
        if dialog.exec_() == QDialog.Accepted:
            self.save_service(dialog)

    def save_service(self, dialog):
        name = dialog.name_text
        price = dialog.price_val
        category_id = dialog.selected_category_id

        if not name:
            return
        try:
            p = float(price)
            if self.order_repo.add_service(
                name,
                p,
                category_id,
                allow_instant=dialog.allow_instant,
                instant_price=dialog.instant_price,
                allow_by_name=dialog.allow_by_name,
                by_name_price=dialog.by_name_price,
                gift_ids=dialog.selected_gift_ids,
            ):
                self.load_services()
                self.show_toast("تم", "تمت الإضافة بنجاح", "SUCCESS")
            else:
                self.show_toast("خطأ", "فشل الحفظ", "ERROR")
        except ValueError:
            self.show_toast("خطأ", "السعر يجب أن يكون رقم", "ERROR")

    def delete_service(self, sid):
        if ConfirmationDialog("تأكيد", "حذف الخدمة؟", self).exec_() == QDialog.Accepted:
            self.order_repo.delete_service(sid)
            self.load_services()
            self.show_toast("تم", "تم الحذف بنجاح", "SUCCESS")
