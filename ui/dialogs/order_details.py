from PyQt5.QtWidgets import (
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QTableWidgetItem,
    QHeaderView,
    QPushButton,
    QFrame,
    QAbstractItemView,
    QWidget,
    QDialog,
)
from PyQt5.QtCore import Qt, QDate
from ..styles import COLORS
from .modern_dialog import ModernDialog
from .confirmation_dialog import ConfirmationDialog
from ..components.toast import ToastNotification
from ..components.modern import (
    ModernButton,
    ModernDateEdit,
    ModernLineEdit,
    ModernComboBox,
)
from ..widgets.modern_table import ModernTableWidget


class OrderDetailsDialog(ModernDialog):
    def __init__(self, order, booking_service, finance_service, current_user, parent=None):
        # Defensive check: Swap if arguments are mixed up
        if isinstance(finance_service, tuple) and not hasattr(
            finance_service, "record_payment"
        ):
            if hasattr(current_user, "record_payment"):
                print(
                    "DEBUG: Swapped finance_service and current_user in OrderDetailsDialog"
                )
                finance_service, current_user = current_user, finance_service

        super().__init__(f"تفاصيل الطلب #{order.id}", parent, width=700, height=750)
        self.order = order
        self.booking_service = booking_service
        self.finance_service = finance_service
        self.current_user = current_user
        self.edit_mode = False
        self.all_services = self.booking_service.get_all_services()

        self.init_ui()

    def init_ui(self):
        # We use self.body_layout for the main content

        # --- Header Section (Client & Invoice Info) ---
        header_layout = QHBoxLayout()

        # Right Side: Client Info
        client_info = QVBoxLayout()

        # View Mode Widgets
        self.lbl_client = QLabel(f"العميل: {self.order.client_name}")
        self.lbl_client.setStyleSheet("font-size: 16px; font-weight: bold;")
        self.lbl_phone = QLabel(f"الهاتف: {self.order.phone}")
        self.lbl_phone.setStyleSheet("font-size: 14px; color: #555;")

        # Edit Mode Widgets
        self.txt_client = ModernLineEdit(placeholder="اسم العميل")
        self.txt_client.setText(self.order.client_name)
        self.txt_client.setVisible(False)

        self.txt_phone = ModernLineEdit(placeholder="رقم الهاتف")
        self.txt_phone.setText(self.order.phone)
        self.txt_phone.setVisible(False)

        client_info.addWidget(self.lbl_client)
        client_info.addWidget(self.txt_client)
        client_info.addWidget(self.lbl_phone)
        client_info.addWidget(self.txt_phone)

        # Left Side: Invoice Info
        invoice_info = QVBoxLayout()
        lbl_id = QLabel(f"فاتورة #{self.order.id}")
        lbl_id.setStyleSheet(
            f"font-size: 18px; font-weight: bold; color: {COLORS['primary']};"
        )

        date_str = self.order.order_date.strftime("%Y-%m-%d")
        time_str = (
            self.order.order_date.strftime("%I:%M %p")
            .replace("PM", "م")
            .replace("AM", "ص")
        )
        lbl_date = QLabel(f"{date_str} | {time_str}")
        lbl_date.setStyleSheet("font-size: 13px; color: #777;")

        invoice_info.addWidget(lbl_id)
        invoice_info.addWidget(lbl_date)

        # Event Date (Shooting Date)
        self.lbl_event_date = QLabel()
        if self.order.event_date:
            self.lbl_event_date.setText(
                f"موعد المناسبة: {self.order.event_date.strftime('%Y-%m-%d')}"
            )
        else:
            self.lbl_event_date.setText("موعد المناسبة: غير محدد")
        self.lbl_event_date.setStyleSheet(
            "font-size: 13px; color: #e67e22; font-weight: bold;"
        )
        invoice_info.addWidget(self.lbl_event_date)

        # Edit Event Date

        self.date_event_edit = ModernDateEdit()
        if self.order.event_date:
            self.date_event_edit.setDate(self.order.event_date)
        else:
            self.date_event_edit.setDate(QDate.currentDate())
        self.date_event_edit.setVisible(False)
        invoice_info.addWidget(self.date_event_edit)

        # Status Badge
        status_layout = QVBoxLayout()
        status_layout.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        lbl_status = QLabel()
        if self.order.status == "delivered":
            lbl_status.setText("  تم التسليم  ")
            lbl_status.setStyleSheet(
                f"background-color: {COLORS['success']}; color: white; border-radius: 12px; padding: 4px 10px; font-weight: bold; font-size: 12px;"
            )
        else:
            lbl_status.setText("  جاري العمل  ")
            lbl_status.setStyleSheet(
                "background-color: #ffc107; color: #333; border-radius: 12px; padding: 4px 10px; font-weight: bold; font-size: 12px;"
            )

        # Combine Header
        header_layout.addLayout(client_info)
        header_layout.addStretch()
        header_layout.addWidget(lbl_status)
        header_layout.addSpacing(10)
        header_layout.addLayout(invoice_info)

        self.body_layout.addLayout(header_layout)

        # Separator
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)
        line.setStyleSheet("background-color: #eee; margin: 10px 0;")
        self.body_layout.addWidget(line)

        # --- Body Section (Table) ---
        # Edit Controls
        self.edit_controls = QHBoxLayout()
        btn_add_row = ModernButton(" + إضافة خدمة ", btn_type="secondary")
        btn_add_row.clicked.connect(self.add_table_row)
        btn_remove_row = ModernButton(" - حذف خدمة ", btn_type="danger")
        btn_remove_row.clicked.connect(self.remove_table_row)

        self.edit_controls.addWidget(btn_add_row)
        self.edit_controls.addWidget(btn_remove_row)
        self.edit_controls.addStretch()

        self.edit_controls_widget = QWidget()
        self.edit_controls_widget.setLayout(self.edit_controls)
        self.edit_controls_widget.setVisible(False)
        self.body_layout.addWidget(self.edit_controls_widget)

        self.table = ModernTableWidget()
        self.table.setColumnCount(5)  # Checkbox, Service, Price, Qty, Notes
        self.table.setHorizontalHeaderLabels(
            ["", "الخدمة", "السعر", "العدد", "ملاحظات"]
        )
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self.table.setColumnWidth(0, 40)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.setColumnHidden(0, True)

        self.load_table_data()
        self.body_layout.addWidget(self.table)

        # --- Footer Section (Financials) ---
        footer_frame = QFrame()
        footer_frame.setStyleSheet(
            "background-color: #f8f9fa; border-radius: 8px; padding: 10px;"
        )
        footer_layout = QHBoxLayout(footer_frame)

        # Total
        l_total = QVBoxLayout()
        l_total.addWidget(
            QLabel("الإجمالي", styleSheet="color: #777; font-size: 12px;")
        )
        self.lbl_total_val = QLabel(
            f"{int(self.order.total_price)} ج.م",
            styleSheet=f"color: {COLORS['success']}; font-weight: bold; font-size: 18px;",
        )
        l_total.addWidget(self.lbl_total_val)
        footer_layout.addLayout(l_total)

        footer_layout.addStretch()

        # Paid
        l_paid = QVBoxLayout()
        l_paid.addWidget(QLabel("المدفوع", styleSheet="color: #777; font-size: 12px;"))
        self.lbl_paid_val = QLabel(
            f"{int(self.order.paid_amount)} ج.م",
            styleSheet="color: #333; font-weight: bold; font-size: 16px;",
        )
        l_paid.addWidget(self.lbl_paid_val)
        footer_layout.addLayout(l_paid)

        footer_layout.addStretch()

        # Remaining
        l_rem = QVBoxLayout()
        rem = self.order.total_price - self.order.paid_amount
        l_rem.addWidget(QLabel("المتبقي", styleSheet="color: #777; font-size: 12px;"))
        rem_color = COLORS["danger"] if rem > 0 else "green"
        self.lbl_rem_val = QLabel(
            f"{int(rem)} ج.م",
            styleSheet=f"color: {rem_color}; font-weight: bold; font-size: 18px;",
        )
        l_rem.addWidget(self.lbl_rem_val)
        footer_layout.addLayout(l_rem)

        self.body_layout.addWidget(footer_frame)

        # --- Gift Delivery Section ---
        # Check if any item has gifts
        has_gifts = False
        for item in (self.order.items if hasattr(self.order, "items") else []):
            if hasattr(item, "gifts") and item.gifts:
                has_gifts = True
                break

        if has_gifts:
            gift_frame = QFrame()
            gift_frame.setStyleSheet(
                "background-color: #f0f7ff; border-radius: 8px; padding: 10px; border: 1px solid #cce5ff;"
            )
            gift_layout = QVBoxLayout(gift_frame)

            gift_layout.addWidget(
                QLabel(
                    "تسليم الهدايا",
                    styleSheet=f"color: {COLORS['primary']}; font-weight: bold; font-size: 14px;",
                )
            )

            # Header
            h_layout = QHBoxLayout()
            h_layout.addWidget(QLabel("الهدية"))
            h_layout.addWidget(QLabel("الحالة"))
            h_layout.addWidget(QLabel("إجراء"))
            gift_layout.addLayout(h_layout)

            for item in self.order.items:
                if not hasattr(item, "gifts"):
                    continue
                for gift_entry in item.gifts:
                    row = QHBoxLayout()

                    # Gift Name
                    gift_name = (
                        gift_entry.gift_item.name if gift_entry.gift_item else "هدية"
                    )
                    lbl_gift_name = QLabel(f"{gift_name}")
                    lbl_gift_name.setAlignment(Qt.AlignCenter)
                    row.addWidget(lbl_gift_name)

                    # Status
                    lbl_status = QLabel()
                    if gift_entry.is_delivered:
                        lbl_status.setText("تم التسليم")
                        lbl_status.setStyleSheet("color: green; font-weight: bold;")
                    else:
                        lbl_status.setText("لم يتم التسليم")
                        lbl_status.setStyleSheet("color: orange; font-weight: bold;")
                    row.addWidget(lbl_status)

                    # Action
                    btn_action = QPushButton()
                    if gift_entry.is_delivered:
                        btn_action.setText("إلغاء التسليم")
                        btn_action.setStyleSheet("color: red; border: none;")
                        btn_action.setCursor(Qt.PointingHandCursor)
                        btn_action.clicked.connect(
                            lambda _, gid=gift_entry.id: self.toggle_gift_delivery(
                                gid, False
                            )
                        )
                    else:
                        btn_action.setText("تسليم")
                        btn_action.setStyleSheet(
                            f"background-color: {COLORS['success']}; color: white; border-radius: 4px; padding: 2px 8px;"
                        )
                        btn_action.setCursor(Qt.PointingHandCursor)
                        btn_action.clicked.connect(
                            lambda _, gid=gift_entry.id: self.toggle_gift_delivery(
                                gid, True
                            )
                        )

                    row.addWidget(btn_action)
                    gift_layout.addLayout(row)

            self.body_layout.addWidget(gift_frame)
        self.actions_layout = self.footer_layout  # Use the existing footer layout
        self.actions_layout.setSpacing(10)

        # Payment Button (New)
        if rem > 0:
            self.btn_pay = ModernButton(
                " سداد دفعة ", icon_name="fa5s.money-bill-wave", btn_type="success"
            )
            self.btn_pay.clicked.connect(self.open_payment_dialog)
            self.actions_layout.addWidget(self.btn_pay)

        # Print
        self.btn_print = ModernButton(
            " طباعة ", icon_name="fa5s.print", btn_type="primary"
        )
        self.btn_print.clicked.connect(self.print_order)
        self.actions_layout.addWidget(self.btn_print)

        # Deliver
        self.btn_deliver = None
        if self.order.status != "delivered":
            self.btn_deliver = ModernButton(
                " تسليم ", icon_name="fa5s.check", btn_type="success"
            )
            self.btn_deliver.clicked.connect(
                lambda: self.deliver_order(
                    self.order.total_price, self.order.paid_amount
                )
            )
            self.actions_layout.addWidget(self.btn_deliver)

        self.actions_layout.addStretch()

        # Edit
        self.btn_edit = ModernButton(
            " تعديل ", icon_name="fa5s.edit", btn_type="secondary"
        )
        self.btn_edit.clicked.connect(self.toggle_edit_mode)
        self.actions_layout.addWidget(self.btn_edit)

        # Delete
        self.btn_delete = ModernButton(
            " حذف ", icon_name="fa5s.trash", btn_type="danger"
        )
        self.btn_delete.clicked.connect(self.delete_order)
        self.actions_layout.addWidget(self.btn_delete)

        # Save / Cancel (Hidden initially)
        self.btn_save = ModernButton(" حفظ ", icon_name="fa5s.save", btn_type="success")
        self.btn_save.clicked.connect(self.save_changes)
        self.btn_save.setVisible(False)

        self.btn_cancel = ModernButton(
            " إلغاء ", icon_name="fa5s.times", btn_type="danger"
        )
        self.btn_cancel.clicked.connect(self.toggle_edit_mode)
        self.btn_cancel.setVisible(False)

        self.actions_layout.addWidget(self.btn_save)
        self.actions_layout.addWidget(self.btn_cancel)

    def open_payment_dialog(self):
        from .payment_dialog import PaymentDialog
        from PyQt5.QtCore import QDate

        rem = self.order.total_price - self.order.paid_amount
        
        # Get current date from TimeService (respecting Time Travel)
        current_date = self.finance_service.time_service.get_current_time().date()
        qdate = QDate(current_date.year, current_date.month, current_date.day)
        
        dialog = PaymentDialog(rem, self, initial_date=qdate)
        if dialog.exec_() == QDialog.Accepted:
            # current_user is a tuple: (id, username, perms, ...)
            current_username = (
                self.current_user[1]
                if isinstance(self.current_user, tuple)
                else "Unknown"
            )

            success, msg = self.finance_service.record_payment(
                self.order.id,
                dialog.amount,
                dialog.date,
                dialog.notes,
                current_username,
            )
            if success:
                self.show_toast("تم", msg, "SUCCESS")
                # Refresh Order Data
                self.order = self.booking_service.get_order_by_id(self.order.id)
                self.update_financial_ui()
            else:
                self.show_toast("خطأ", msg, "ERROR")

    def update_financial_ui(self):
        self.lbl_total_val.setText(f"{int(self.order.total_price)} ج.م")
        self.lbl_paid_val.setText(f"{int(self.order.paid_amount)} ج.م")
        rem = self.order.total_price - self.order.paid_amount
        rem_color = COLORS["danger"] if rem > 0 else "green"
        self.lbl_rem_val.setStyleSheet(
            f"color: {rem_color}; font-weight: bold; font-size: 18px;"
        )
        self.lbl_rem_val.setText(f"{int(rem)} ج.م")

        # Hide payment button if fully paid
        if hasattr(self, "btn_pay"):
            self.btn_pay.setVisible(rem > 0)

    # ... (Keep other methods like load_table_data, add_table_row, etc. but ensure they use Modern widgets if needed) ...
    # For brevity, I'm assuming the rest of the methods are compatible or will be updated if I see they use legacy widgets explicitly.
    # Actually, add_table_row uses QComboBox and QTableWidgetItem. That's fine for now, but ModernTableWidget handles styling.

    def load_table_data(self):
        self.table.setRowCount(0)
        items = self.order.items if hasattr(self.order, "items") else []
        for item in items:
            self.add_table_row(item.service_name, item.price, item.qty, item.notes)

    def add_table_row(self, name="", price=0, qty=1, notes=""):
        row = self.table.rowCount()
        self.table.insertRow(row)

        # Checkbox
        chk_item = QTableWidgetItem()
        chk_item.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
        chk_item.setCheckState(Qt.Unchecked)
        self.table.setItem(row, 0, chk_item)

        if self.edit_mode:
            # Service ComboBox
            combo = ModernComboBox()  # Use Modern if available, or QComboBox
            combo.addItem("اختر خدمة...", 0)
            selected_idx = 0
            for i, srv in enumerate(self.all_services):
                combo.addItem(srv.name, srv.price)
                if srv.name == name:
                    selected_idx = i + 1
            combo.setCurrentIndex(selected_idx)
            combo.currentIndexChanged.connect(
                lambda idx, r=row: self.update_price(r, idx)
            )
            self.table.setCellWidget(row, 1, combo)
        else:
            self.table.setItem(row, 1, QTableWidgetItem(name))

        self.table.setItem(row, 2, QTableWidgetItem(str(int(price))))
        self.table.setItem(row, 3, QTableWidgetItem(str(qty)))
        self.table.setItem(row, 4, QTableWidgetItem(notes or ""))

    def update_price(self, row, idx):
        combo = self.table.cellWidget(row, 1)
        if combo:
            price = combo.currentData()
            if price is not None:
                self.table.setItem(row, 2, QTableWidgetItem(str(int(price))))

    def remove_table_row(self):
        rows_to_remove = []
        for i in range(self.table.rowCount()):
            item = self.table.item(i, 0)
            if item and item.checkState() == Qt.Checked:
                rows_to_remove.append(i)

        if not rows_to_remove:
            self.show_toast(
                "تنبيه", "الرجاء تحديد الخدمات المراد حذفها أولاً.", "WARNING"
            )
            return

        for row in sorted(rows_to_remove, reverse=True):
            self.table.removeRow(row)

    def toggle_edit_mode(self):
        self.edit_mode = not self.edit_mode

        # Toggle Visibility
        self.lbl_client.setVisible(not self.edit_mode)
        self.lbl_phone.setVisible(not self.edit_mode)
        self.lbl_event_date.setVisible(not self.edit_mode)

        self.txt_client.setVisible(self.edit_mode)
        self.txt_phone.setVisible(self.edit_mode)
        self.date_event_edit.setVisible(self.edit_mode)

        self.edit_controls_widget.setVisible(self.edit_mode)

        self.btn_print.setVisible(not self.edit_mode)
        if self.btn_deliver:
            self.btn_deliver.setVisible(not self.edit_mode)
        self.btn_edit.setVisible(not self.edit_mode)
        self.btn_delete.setVisible(not self.edit_mode)
        if hasattr(self, "btn_pay"):
            self.btn_pay.setVisible(not self.edit_mode)

        self.btn_save.setVisible(self.edit_mode)
        self.btn_cancel.setVisible(self.edit_mode)

        # Reload table to switch between Text and ComboBox
        self.load_table_data()

        # Toggle Table Editing
        trigger = (
            QAbstractItemView.DoubleClicked
            if self.edit_mode
            else QAbstractItemView.NoEditTriggers
        )
        self.table.setEditTriggers(trigger)
        self.table.setColumnHidden(0, not self.edit_mode)  # Toggle Checkbox Column

    def save_changes(self):
        new_client = self.txt_client.text()
        new_phone = self.txt_phone.text()
        new_event_date = self.date_event_edit.date().toPyDate()

        items_data = []
        for i in range(self.table.rowCount()):
            # Get Name (Col 1)
            if self.edit_mode:
                combo = self.table.cellWidget(i, 1)
                name = combo.currentText() if combo else ""
                if name == "اختر خدمة...":
                    continue  # Skip empty
            else:
                name = self.table.item(i, 1).text()

            try:
                price = float(self.table.item(i, 2).text())
                qty = int(self.table.item(i, 3).text())
            except ValueError:
                self.show_toast(
                    "خطأ", "تأكد من إدخال أرقام صحيحة للسعر والكمية", "ERROR"
                )
                return
            notes = self.table.item(i, 4).text() if self.table.item(i, 4) else ""
            items_data.append((name, price, qty, notes))

        success = self.booking_service.update_order(
            self.order.id, new_client, new_phone, items_data, event_date=new_event_date
        )
        if success:
            self.show_toast("تم", "تم حفظ التعديلات بنجاح", "SUCCESS")
            # Update local object to reflect changes immediately
            self.order.client_name = new_client
            self.order.phone = new_phone
            self.order.event_date = new_event_date
            # Reload full object from DB to get fresh calculations
            self.order = self.booking_service.get_order_by_id(self.order.id)

            # Update UI
            self.lbl_client.setText(f"العميل: {self.order.client_name}")
            self.lbl_phone.setText(f"الهاتف: {self.order.phone}")
            if self.order.event_date:
                self.lbl_event_date.setText(
                    f"موعد المناسبة: {self.order.event_date.strftime('%Y-%m-%d')}"
                )
            else:
                self.lbl_event_date.setText("موعد المناسبة: غير محدد")

            self.update_financial_ui()
            self.toggle_edit_mode()
        else:
            self.show_toast("خطأ", "حدث خطأ أثناء حفظ التعديلات", "ERROR")

    def deliver_order(self, total, paid):
        remaining = total - paid
        if remaining > 0:
            dialog = ConfirmationDialog(
                "تحصيل", f"متبقي {int(remaining)} ج.م، هل تم التحصيل؟", self
            )
            if dialog.exec_() == QDialog.Rejected:
                return
            # Use new payment system for delivery payment
            current_username = (
                self.current_user[1]
                if isinstance(self.current_user, tuple)
                else "Unknown"
            )
            self.finance_service.record_payment(
                self.order.id,
                remaining,
                QDate.currentDate().toPyDate(),
                "سداد عند التسليم",
                current_username,
            )

        self.booking_service.toggle_order_status(self.order.id)
        self.show_toast("تم", "تم تسليم الطلب بنجاح", "SUCCESS")
        self.accept()

    def delete_order(self):
        dialog = ConfirmationDialog(
            "تأكيد", "هل أنت متأكد من حذف هذا الإيصال نهائياً؟", self
        )
        if dialog.exec_() == QDialog.Accepted:
            self.booking_service.delete_order(self.order.id)
            self.accept()

    def print_order(self):
        from services.print_service import PrintService

        printer = PrintService()
        printer.print_invoice(self.order)

    def toggle_gift_delivery(self, gift_entry_id, new_status):
        success = self.booking_service.update_gift_delivery_status(gift_entry_id, new_status)
        if success:
            self.show_toast("تم", "تم تحديث حالة الهدية", "SUCCESS")
            # Refresh Order
            self.order = self.booking_service.get_order_by_id(self.order.id)
            self.refresh_ui()
        else:
            self.show_toast("خطأ", "فشل تحديث الحالة", "ERROR")

    def refresh_ui(self):
        # Clear Layout
        while self.body_layout.count():
            item = self.body_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                # Recursively delete layout items if needed, but takeAt usually removes the item wrapping the layout
                # Layouts are tricky. simpler to just delete the container if body was a widget, but body_layout is on a widget.
                # Let's try to just delete widgets.
                pass

        # Clear Footer Layout (Actions)
        while self.footer_layout.count():
            item = self.footer_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        self.init_ui()

    def show_toast(self, title, message, type="INFO"):
        # Try to show on self (dialog)
        toast = ToastNotification(
            self,
            title,
            message,
            color=COLORS["success"] if type == "SUCCESS" else COLORS["danger"],
        )
        toast.show_toast()
