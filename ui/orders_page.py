from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QTableWidgetItem,
    QHeaderView,
    QFrame,
    QAbstractItemView,
    QDialog,
    QMessageBox,
)
from PyQt5.QtCore import Qt, QDate, QThread, pyqtSignal
from PyQt5.QtGui import QColor
from .styles import COLORS
from .dialogs import OrderDetailsDialog, ConfirmationDialog
from .components import (
    ModernButton,
    ModernTabWidget,
    ToastNotification,
)
from .widgets.modern_table import ModernTableWidget


class OrderLoader(QThread):
    data_loaded = pyqtSignal(object)

    def __init__(
        self,
        view_mode,
        query,
        start_date,
        end_date,
        category_ids,
        generation,
        container,
    ):
        super().__init__()
        self.view_mode = view_mode
        self.query = query
        self.start_date = start_date
        self.end_date = end_date
        self.category_ids = category_ids
        self.generation = generation
        self.container = container

    def run(self):
        # Create a new scope (new session) for this thread
        if not hasattr(self.container, "create_scope"):
            print(
                f"CRITICAL ERROR: OrderLoader.container is not a ServiceContainer! It is: {type(self.container)}"
            )
            return

        scoped_container = self.container.create_scope()
        try:
            # Use services from the scoped container
            booking_service = scoped_container.booking_service
            finance_service = scoped_container.finance_service

            if self.view_mode == "transactions":
                report = finance_service.get_daily_financial_report(self.start_date)
                transactions = report["transactions"]
                if self.query:
                    transactions = [
                        t
                        for t in transactions
                        if self.query in t["client"] or str(t["order_id"]) in self.query
                    ]
                self.data_loaded.emit((self.generation, transactions))
            else:
                orders = booking_service.get_orders(
                    self.query, self.start_date, self.end_date, self.category_ids
                )
                self.data_loaded.emit((self.generation, orders))
        except Exception as e:
            print(f"Error in OrderLoader: {e}")
        finally:
            scoped_container.close()


class OrdersPage(QWidget):
    def __init__(
        self,
        container,  # New Arg
        booking_service,  # Keep for compat or remove if fully switched
        finance_service,
        current_user=None,
        enable_tabs=True,
        enable_all_tab=True,
        custom_tabs=None,
        notification_service=None,
        file_transfer_service=None,
    ):
        super().__init__()

        if not hasattr(container, "create_scope"):
            print(
                f"CRITICAL ERROR: OrdersPage received invalid container: {type(container)}"
            )
            # Try to recover or find the real container if possible, or just fail loudly

        self.container = container  # Store container

        self.notif_service = notification_service
        self.file_transfer_service = file_transfer_service

        self.booking_service = booking_service
        self.finance_service = finance_service
        self.current_user = current_user
        self.enable_tabs = enable_tabs
        self.enable_all_tab = enable_all_tab
        self.custom_tabs = custom_tabs
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        if self.enable_tabs:
            self.tabs = ModernTabWidget()
            layout.addWidget(self.tabs)

            cats = self.booking_service.get_all_categories()

            if self.custom_tabs:
                for tab_conf in self.custom_tabs:
                    keywords = tab_conf.get("keywords", [])
                    matched_ids = []
                    for c in cats:
                        if not c.show_in_bookings_tab:
                            continue
                        name_lower = c.name.lower()
                        for kw in keywords:
                            if kw.lower() in name_lower:
                                matched_ids.append(c.id)
                                break

                    if matched_ids:
                        page = OrderListWidget(
                            self.container,  # Pass container
                            self.booking_service,
                            self.finance_service,
                            matched_ids,
                            self.current_user,
                            self,
                            view_mode="bookings",
                            notification_service=self.notif_service,
                            file_transfer_service=self.file_transfer_service,
                        )
                        self.tabs.addTab(page, tab_conf["label"])
            else:
                # Default Tabs behavior (All + Categories)
                if self.enable_all_tab:
                    self.tab_all = OrderListWidget(
                        self.container,
                        self.booking_service,
                        self.finance_service,
                        None,
                        self.current_user,
                        self,
                        view_mode="bookings",
                        notification_service=self.notif_service,
                        file_transfer_service=self.file_transfer_service,
                    )
                    self.tabs.addTab(self.tab_all, "الكل")

                for c in cats:
                    if c.show_in_bookings_tab:
                        page = OrderListWidget(
                            self.container,
                            self.booking_service,
                            self.finance_service,
                            [c.id],
                            self.current_user,
                            self,
                            view_mode="bookings",
                            notification_service=self.notif_service,
                            file_transfer_service=self.file_transfer_service,
                        )
                        self.tabs.addTab(page, c.name)

        else:
            # No tabs, just list
            self.list_widget = OrderListWidget(
                self.container,
                self.booking_service,
                self.finance_service,
                None,
                self.current_user,
                self,
                view_mode="bookings",
                notification_service=self.notif_service,
                file_transfer_service=self.file_transfer_service,
            )
            layout.addWidget(self.list_widget)

            btn_end_day = ModernButton(
                " إنهاء المعاملات اليومية (تقرير اليوم) ",
                icon_name="fa5s.flag-checkered",
                btn_type="danger",
            )
            btn_end_day.clicked.connect(self.open_daily_report)
            layout.addWidget(btn_end_day)

    def open_daily_report(self):
        from .dialogs.daily_counter_dialog import DailyCounterDialog
        import datetime

        today = datetime.date.today()
        dialog = DailyCounterDialog(self.booking_service, today, self)
        dialog.exec_()

    def load_data(self):
        if self.enable_tabs:
            for i in range(self.tabs.count()):
                widget = self.tabs.widget(i)
                if isinstance(widget, OrderListWidget):
                    widget.load_data()
        else:
            for child in self.findChildren(OrderListWidget):
                child.load_data()


class OrderListWidget(QWidget):
    def __init__(
        self,
        container,
        booking_service,
        finance_service,
        category_ids=None,
        current_user=None,
        parent_page=None,
        fixed_date=None,
        view_mode="transactions",
        notification_service=None,
        file_transfer_service=None,
    ):
        super().__init__()
        if not hasattr(container, "create_scope"):
            print(
                f"CRITICAL ERROR: OrderListWidget received invalid container: {type(container)}"
            )
        self.container = container
        self.notif_service = notification_service
        self.file_transfer_service = file_transfer_service
        self.booking_service = booking_service
        self.finance_service = finance_service

        self.category_ids = category_ids
        self.current_user = current_user
        self.parent_page = parent_page
        self.fixed_date = fixed_date
        self.view_mode = view_mode

        self.table_id_str = f"Orders_{view_mode}"
        if category_ids:
            self.table_id_str += f"_{'_'.join(map(str, category_ids))}"

        self.loader = None
        self.search_generation = 0
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # 1. Search & Refresh (Unified Filter)
        header = QFrame()
        header.setObjectName("Card")
        h_layout = QHBoxLayout(header)

        from .components.unified_filter import UnifiedFilterWidget

        self.filter_widget = UnifiedFilterWidget(
            self, show_date_range=True, show_search=True
        )

        if self.fixed_date:
            # If fixed date (e.g. from Archive), we might want to lock it or hide it.
            # UnifiedFilterWidget doesn't support locking yet.
            # Let's just set dates and maybe hide?
            # Or just let user change it?
            # Archive page usually implies "Details of THIS day".
            # Let's hide the filter widget if fixed_date is present, or pre-fill it.
            # The original code hid the date picker.
            # Let's pre-fill and hide date part if fixed_date.
            self.filter_widget.date_from.setDate(self.fixed_date)
            self.filter_widget.date_to.setDate(self.fixed_date)
            if self.fixed_date:
                self.filter_widget.date_from.setReadOnly(True)
                self.filter_widget.date_to.setReadOnly(True)
                # Or just hide the date inputs?
                # self.filter_widget.show_date_range = False # This is init param, can't change after.
                # Let's just leave it as is, user can see the date.

        self.filter_widget.filter_changed.connect(self.load_data)
        h_layout.addWidget(self.filter_widget)

        layout.addWidget(header)

        # 2. Table
        self.table = ModernTableWidget(table_id=self.table_id_str)

        if self.view_mode == "transactions":
            # New Columns for Unified Report
            self.columns = [
                "#",
                "العميل",
                "نوع العملية",
                "الخدمة / البيان",
                "المبلغ",
                "ملاحظات",
                "إجراءات",
            ]
        else:
            self.columns = [
                "#",
                "العميل",
                "الهاتف",
                "الخدمة",
                "تاريخ الحجز",
                "تاريخ المناسبة",
                "الإجمالي",
                "المدفوع",
                "المتبقي",
                "الحالة",
                "إجراءات",
            ]

        if self.view_mode == "transactions":
            # ["#", "العميل", "نوع العملية", "الخدمة / البيان", "المبلغ", "ملاحظات", "إجراءات"]
            config = {
                0: 50,  # ID
                1: QHeaderView.Stretch,  # Client
                2: 120,  # Type
                3: QHeaderView.Stretch,  # Service
                4: 100,  # Amount
                5: QHeaderView.Stretch,  # Notes
                6: 120,  # Actions
            }
        else:
            # ["#", "العميل", "الهاتف", "الخدمة", "تاريخ الحجز", "تاريخ المناسبة", "الإجمالي", "المدفوع", "المتبقي", "الحالة", "إجراءات"]
            config = {
                0: 50,  # ID
                1: QHeaderView.Stretch,  # Client
                2: 120,  # Phone
                3: QHeaderView.Stretch,  # Service
                4: 110,  # Order Date
                5: 110,  # Event Date
                6: 90,  # Total
                7: 90,  # Paid
                8: 90,  # Remaining
                9: 120,  # Status
                10: 120,  # Actions
            }

        self.table.set_columns(self.columns, column_config=config)
        self.table.set_row_config(height=60, interactive=True)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.doubleClicked.connect(self.open_details_row)

        layout.addWidget(self.table)

        lbl_hint = QLabel("تلميح: يمكنك تغيير عرض الأعمدة وسيتم حفظها تلقائياً.")
        lbl_hint.setStyleSheet("color: #777; font-style: italic;")
        layout.addWidget(lbl_hint)

        # self.load_data() # Removed for lazy loading

    def load_data(self, criteria=None):
        if criteria is None:
            criteria = self.filter_widget.get_criteria()

        query = criteria.get("query", "")
        start_date = criteria.get("start_date", QDate.currentDate().toPyDate())
        end_date = criteria.get("end_date", QDate.currentDate().toPyDate())

        self.table.setRowCount(0)

        # Increment generation to invalidate previous results
        self.search_generation += 1

        # Do not terminate previous thread, just let it finish and ignore result
        # if self.loader and self.loader.isRunning():
        #     self.loader.terminate()
        #     self.loader.wait()

        self.loader = OrderLoader(
            self.view_mode,
            query,
            start_date,
            end_date,
            self.category_ids,
            self.search_generation,
            self.container,
        )
        self.loader.data_loaded.connect(self.on_data_loaded)
        self.loader.start()

    def on_data_loaded(self, result):
        generation, data = result

        # Ignore results from old generations
        if generation != self.search_generation:
            return

        self.table.setRowCount(0)

        if self.view_mode == "transactions":
            transactions = data
            for i, t in enumerate(transactions):
                self.table.insertRow(i)
                # ["#", "العميل", "نوع العملية", "الخدمة / البيان", "المبلغ", "ملاحظات", "إجراءات"]
                self.table.setItem(i, 0, QTableWidgetItem(str(t["order_id"])))
                self.table.setItem(i, 1, QTableWidgetItem(t["client"]))

                type_item = QTableWidgetItem(t["type"])
                if t["type"] == "حجز جديد":
                    type_item.setForeground(QColor(COLORS["primary"]))
                else:
                    type_item.setForeground(QColor(COLORS["success"]))
                self.table.setItem(i, 2, type_item)

                self.table.setItem(i, 3, QTableWidgetItem(t["service"]))
                self.table.setItem(i, 4, QTableWidgetItem(f"{int(t['amount'])}"))
                self.table.setItem(i, 5, QTableWidgetItem(t["notes"]))

                # Actions
                self.table.add_action_buttons(
                    i,
                    6,
                    [
                        {
                            "icon": "fa5s.eye",
                            "color": "#17a2b8",
                            "callback": lambda _, oid=t["order_id"]: self.open_details(
                                oid
                            ),
                            "tooltip": "عرض التفاصيل",
                        }
                    ],
                )

        else:
            orders = data
            for i, row in enumerate(orders):
                self.table.insertRow(i)

                item_id = QTableWidgetItem(str(row.id))
                item_client = QTableWidgetItem(row.client_name)

                self.table.setItem(i, 0, item_id)
                self.table.setItem(i, 1, item_client)
                self.table.setItem(i, 2, QTableWidgetItem(row.phone))

                # Service Column
                service_str = (
                    " - ".join([item.service_name for item in row.items])
                    if row.items
                    else "-"
                )
                self.table.setItem(i, 3, QTableWidgetItem(service_str))

                date_str = (
                    row.order_date.strftime("%Y-%m-%d  %I:%M %p")
                    .replace("PM", "م")
                    .replace("AM", "ص")
                )
                self.table.setItem(i, 4, QTableWidgetItem(date_str))

                event_date = str(row.event_date) if row.event_date else "-"
                self.table.setItem(i, 5, QTableWidgetItem(event_date))

                self.table.setItem(i, 6, QTableWidgetItem(str(int(row.total_price))))
                self.table.setItem(i, 7, QTableWidgetItem(str(int(row.paid_amount))))

                rem_item = QTableWidgetItem(str(int(row.remaining_amount)))
                if row.remaining_amount > 0:
                    rem_item.setForeground(Qt.red)
                self.table.setItem(i, 8, rem_item)

                status = "تم التسليم" if row.status == "delivered" else "جاري / متبقي"
                st_item = QTableWidgetItem(status)
                if row.status == "delivered":
                    st_item.setForeground(Qt.darkGreen)
                self.table.setItem(i, 9, st_item)

                # Actions
                self.table.add_action_buttons(
                    i,
                    10,
                    [
                        {
                            "icon": "fa5s.edit",
                            "color": "#17a2b8",
                            "callback": lambda _, oid=row.id: self.open_details(oid),
                            "tooltip": "تعديل",
                        },
                        {
                            "icon": "fa5s.trash",
                            "color": "#dc3545",
                            "callback": lambda _, oid=row.id: self.delete_order(oid),
                            "tooltip": "حذف",
                        },
                        {
                            "icon": "fa5b.whatsapp",
                            "color": "#25D366",
                            "callback": lambda _, oid=row.id, n=row.client_name, p=row.phone: self.send_whatsapp_request(
                                oid, n, p
                            ),
                            "tooltip": "إرسال للمصمم (واتساب)",
                        },
                    ],
                )

    def open_details_row(self):
        row = self.table.currentRow()
        if row >= 0:
            oid = self.table.item(row, 0).text()
            self.open_details(oid)

    def open_details(self, order_id):
        order = self.booking_service.get_order_details(order_id)
        if order:
            dialog = OrderDetailsDialog(
                order,
                self.booking_service,
                self.finance_service,
                self.current_user,
                self,
            )
            if dialog.exec_() == QDialog.Accepted:
                self.load_data()

    def delete_order(self, order_id):
        dialog = ConfirmationDialog(
            "حذف الحجز", "هل أنت متأكد من حذف هذا الحجز نهائياً؟", self
        )
        if dialog.exec_() == QDialog.Accepted:
            if self.booking_service.delete_order(order_id):
                if self.window():
                    ToastNotification(
                        self.window(), "تم", "تم حذف الحجز بنجاح", "SUCCESS"
                    ).show_toast()
                self.load_data()
            else:
                if self.window():
                    ToastNotification(
                        self.window(), "خطأ", "فشل حذف الحجز", "ERROR"
                    ).show_toast()

    def send_whatsapp_request(self, order_id, name, phone):
        if not self.notif_service:
            QMessageBox.warning(self, "خطأ", "خدمة الإشعارات غير متوفرة.")
            return

        # NEW LOGIC: Open ImageProcessorDialog locally
        from .dialogs.image_processor_dialog import ImageProcessorDialog

        # We need target IP (Designer IP)
        # We can get it from SettingsRepo, but we don't have it here directly.
        # However, NotificationService has access to SettingsRepo.
        # Let's expose a helper or just use NotificationService to get it?
        # NotificationService.settings_repo is available.

        target_ip = ""
        if hasattr(self.notif_service, "settings_repo"):
            target_ip = self.notif_service.settings_repo.get_setting("designer_ip", "")

        if not target_ip:
            QMessageBox.warning(
                self, "تنبيه", "لم يتم تحديد عنوان IP للمصمم في الإعدادات."
            )
            return

        dialog = ImageProcessorDialog(
            self,
            client_name=name,
            phone=phone,
            order_id=order_id,
            file_transfer_service=self.file_transfer_service,
            target_ip=target_ip,
        )
        dialog.exec_()
