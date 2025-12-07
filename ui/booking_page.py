from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QFrame,
    QGroupBox,
    QHeaderView,
    QTableWidgetItem,
    QCheckBox,
)
from PyQt5.QtCore import Qt, QDate, pyqtSignal, QTime
from .styles import COLORS
from services.print_service import PrintService
from .components.toast import ToastNotification
from utils.logger import setup_logger
from services.booking_service import BookingService

# Modern Components
from .components.modern import (
    ModernButton,
    ModernLineEdit,
    ModernComboBox,
    ModernDateEdit,
    ModernCheckBox,
    ModernSpinBox,
)
from .widgets.modern_table import ModernTableWidget

logger = setup_logger("booking_page")


class BookingPage(QWidget):
    booking_saved = pyqtSignal()

    def __init__(self, booking_service, finance_service):
        super().__init__()
        self.booking_service = booking_service
        self.finance_service = finance_service
        self.printer = PrintService()
        self.categories = []  # Cache categories
        self.current_category = None
        self.init_ui()
        self.load_categories_combo()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # 1. Header Card (Client & Basic Info)
        header_card = QFrame()
        header_card.setObjectName("Card")
        header_layout = QGridLayout(header_card)
        header_layout.setSpacing(15)
        header_layout.setContentsMargins(15, 15, 15, 15)

        # Row 0: Client Info
        header_layout.addWidget(QLabel("اسم العميل:"), 0, 0)
        self.inp_client = ModernLineEdit(placeholder="ابحث أو اكتب اسم جديد...")
        header_layout.addWidget(self.inp_client, 0, 1)

        header_layout.addWidget(QLabel("رقم الهاتف:"), 0, 2)
        self.inp_phone = ModernLineEdit(placeholder="رقم الهاتف")
        header_layout.addWidget(self.inp_phone, 0, 3)

        header_layout.addWidget(QLabel("تاريخ الحجز:"), 0, 4)
        self.date_edit = ModernDateEdit()
        # Use TimeService for initial date
        current_date = self.finance_service.time_service.get_current_time().date()
        self.date_edit.setDate(QDate(current_date.year, current_date.month, current_date.day))
        header_layout.addWidget(self.date_edit, 0, 5)

        # Connect to Time Travel signal
        self.finance_service.time_service.time_travel_toggled.connect(self.on_time_travel_toggled)

        # Row 1: Category & Service
        header_layout.addWidget(QLabel("الفئة:"), 1, 0)
        self.combo_categories = ModernComboBox()
        self.combo_categories.currentIndexChanged.connect(self.on_category_changed)
        header_layout.addWidget(self.combo_categories, 1, 1)

        header_layout.addWidget(QLabel("الخدمة:"), 1, 2)
        self.combo_services = ModernComboBox()
        header_layout.addWidget(self.combo_services, 1, 3)

        # Row 2: Options & Add Button
        self.chk_female = ModernCheckBox("طلب تصوير أنسة")
        self.chk_female.setStyleSheet(f"color: {COLORS['primary']}; font-weight: bold;")
        self.chk_female.setVisible(False)
        header_layout.addWidget(self.chk_female, 2, 1)

        self.chk_instant = ModernCheckBox("تسليم فوري")
        self.chk_instant.setStyleSheet(
            f"color: {COLORS['warning']}; font-weight: bold;"
        )
        self.chk_instant.setVisible(False)
        header_layout.addWidget(self.chk_instant, 2, 0)

        self.chk_by_name = ModernCheckBox("خدمة بالاسم")
        self.chk_by_name.setStyleSheet(
            f"color: {COLORS['success']}; font-weight: bold;"
        )
        self.chk_by_name.setVisible(False)
        header_layout.addWidget(self.chk_by_name, 2, 2)

        # Row 3: Gifts Selection (Dynamic)
        self.grp_gifts = QGroupBox("اختيار الهدايا")
        self.grp_gifts.setVisible(False)
        self.grp_gifts.setStyleSheet(
            f"QGroupBox {{ font-weight: bold; border: 1px solid {COLORS['border']}; border-radius: 8px; margin-top: 10px; padding-top: 10px; }} QGroupBox::title {{ subcontrol-origin: margin; left: 10px; padding: 0 5px; }}"
        )
        self.gifts_layout = QVBoxLayout(self.grp_gifts)
        header_layout.addWidget(self.grp_gifts, 3, 0, 1, 4)  # Span all columns

        btn_add = ModernButton(
            " إضافة للفاتورة ", icon_name="fa5s.plus", btn_type="primary"
        )
        btn_add.clicked.connect(self.add_service_to_table)
        header_layout.addWidget(btn_add, 2, 3)

        main_layout.addWidget(header_card)

        # 1.5 Event Details Form (Hidden by default)
        self.grp_event_details = QGroupBox("تفاصيل الزفاف / المناسبة")
        self.grp_event_details.setVisible(False)
        self.grp_event_details.setStyleSheet(
            f"QGroupBox {{ font-weight: bold; border: 1px solid {COLORS['border']}; border-radius: 8px; margin-top: 10px; padding-top: 10px; }} QGroupBox::title {{ subcontrol-origin: margin; left: 10px; padding: 0 5px; }}"
        )

        event_layout = QGridLayout(self.grp_event_details)
        event_layout.setSpacing(15)

        # Mandatory Fields
        self.lbl_groom = QLabel("اسم العريس:")
        event_layout.addWidget(self.lbl_groom, 0, 0)
        self.inp_groom = ModernLineEdit(placeholder="اسم العريس")
        event_layout.addWidget(self.inp_groom, 0, 1)

        self.lbl_bride = QLabel("اسم العروسة:")
        event_layout.addWidget(self.lbl_bride, 0, 2)
        self.inp_bride = ModernLineEdit(placeholder="اسم العروسة")
        event_layout.addWidget(self.inp_bride, 0, 3)

        self.lbl_address = QLabel("العنوان:")
        event_layout.addWidget(self.lbl_address, 1, 0)
        self.inp_address = ModernLineEdit(placeholder="العنوان بالتفصيل")
        event_layout.addWidget(self.inp_address, 1, 1, 1, 3)  # Span 3 cols

        # Date & Time
        event_layout.addWidget(QLabel("تاريخ المناسبة:"), 2, 0)
        self.date_event = ModernDateEdit()
        self.date_event.setDate(QDate.currentDate())
        event_layout.addWidget(self.date_event, 2, 1)

        self.lbl_time = QLabel("وقت التصوير:")
        event_layout.addWidget(self.lbl_time, 2, 2)
        from PyQt5.QtWidgets import QTimeEdit

        self.time_event = QTimeEdit()
        self.time_event.setDisplayFormat("hh:mm AP")
        self.time_event.setTime(QTime(18, 0))  # Default 6 PM
        self.time_event.setFixedHeight(40)
        self.time_event.setStyleSheet(
            f"border: 1px solid {COLORS['border']}; border-radius: 8px; padding: 5px; background: white;"
        )
        event_layout.addWidget(self.time_event, 2, 3)

        # Delivery Date
        event_layout.addWidget(QLabel("تاريخ الاستلام:"), 3, 0)
        self.date_delivery = ModernDateEdit()
        self.date_delivery.setDate(QDate.currentDate().addDays(30))  # Default +30 days
        event_layout.addWidget(self.date_delivery, 3, 1)

        main_layout.addWidget(self.grp_event_details)

        # 2. Invoice Table
        self.table = ModernTableWidget(table_id="Booking_Invoice_Table")
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(
            ["الخدمة", "السعر", "العدد", "الإجمالي", "حذف"]
        )
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Fixed)
        self.table.setColumnWidth(4, 50)

        main_layout.addWidget(self.table)

        # 3. Footer (Totals & Actions)
        footer_card = QFrame()
        footer_card.setObjectName("Card")
        footer_layout = QHBoxLayout(footer_card)
        footer_layout.setContentsMargins(15, 15, 15, 15)

        # Totals
        totals_layout = QVBoxLayout()
        self.lbl_total = QLabel("الإجمالي: 0 ج.م")
        self.lbl_total.setStyleSheet(
            f"font-size: 18px; font-weight: bold; color: {COLORS['primary']};"
        )
        totals_layout.addWidget(self.lbl_total)

        paid_row = QHBoxLayout()
        paid_row.addWidget(QLabel("المدفوع:"))
        self.spin_paid = ModernSpinBox()
        self.spin_paid.setRange(0, 100000)
        self.spin_paid.setSuffix(" ج.م")
        self.spin_paid.valueChanged.connect(self.update_remaining)
        paid_row.addWidget(self.spin_paid)
        totals_layout.addLayout(paid_row)

        self.lbl_remaining = QLabel("المتبقي: 0 ج.م")
        self.lbl_remaining.setStyleSheet(
            f"font-size: 16px; font-weight: bold; color: {COLORS['danger']};"
        )
        totals_layout.addWidget(self.lbl_remaining)

        footer_layout.addLayout(totals_layout)
        footer_layout.addStretch()

        # Actions
        actions_layout = QVBoxLayout()

        btn_save = ModernButton(
            " حفظ الحجز ", icon_name="fa5s.save", btn_type="success"
        )
        btn_save.clicked.connect(self.save_booking)
        actions_layout.addWidget(btn_save)

        btn_print = ModernButton(
            " حفظ وطباعة ", icon_name="fa5s.print", btn_type="primary"
        )
        btn_print.clicked.connect(lambda: self.save_booking(print_invoice=True))
        actions_layout.addWidget(btn_print)

        footer_layout.addLayout(actions_layout)

        main_layout.addWidget(footer_card)

        self.combo_services.currentIndexChanged.connect(self.on_service_changed)

    # ... (Keep existing methods) ...

    def load_categories_combo(self):
        self.combo_categories.clear()
        self.categories = self.booking_service.get_all_categories()

        self.combo_categories.addItem("اختر الفئة...", userData=None)
        for cat in self.categories:
            self.combo_categories.addItem(cat.name, userData=cat.id)

    def on_category_changed(self, index):
        if index <= 0:
            self.current_category = None
            self.combo_services.clear()
            self.chk_female.setVisible(False)
            self.grp_event_details.setVisible(False)
            return

        cat_id = self.combo_categories.currentData()
        # Find category object
        self.current_category = next(
            (c for c in self.categories if c.id == cat_id), None
        )

        if self.current_category:
            # Update Services
            self.combo_services.clear()
            services = self.booking_service.get_services_by_category(cat_id)
            for srv in services:
                self.combo_services.addItem(f"{srv.name} ({int(srv.price)} ج.م)", userData=srv)

            # Update UI based on category flags
            self.chk_female.setVisible(self.current_category.has_female_photographer)

            # Show/Hide Event Details based on flags
            # Logic:
            # - requires_wedding_info (Video): Show ALL (Groom, Bride, Address, Dates)
            # - requires_event_date (Photos): Show ONLY Dates, HIDE Groom/Bride/Address

            req_wedding = self.current_category.requires_wedding_info
            req_date = self.current_category.requires_event_date

            if req_wedding:
                self.grp_event_details.setVisible(True)
                self.inp_groom.setVisible(True)
                self.lbl_groom.setVisible(True)
                self.inp_bride.setVisible(True)
                self.lbl_bride.setVisible(True)
                self.inp_address.setVisible(True)
                self.lbl_address.setVisible(True)
                self.time_event.setVisible(True)
                self.lbl_time.setVisible(True)
            elif req_date:
                self.grp_event_details.setVisible(True)
                self.inp_groom.setVisible(False)
                self.lbl_groom.setVisible(False)
                self.inp_bride.setVisible(False)
                self.lbl_bride.setVisible(False)
                self.inp_address.setVisible(False)
                self.lbl_address.setVisible(False)
                self.time_event.setVisible(False)
                self.lbl_time.setVisible(False)
            else:
                self.grp_event_details.setVisible(False)

    def on_service_changed(self, index):
        if index < 0:
            self.chk_instant.setVisible(False)
            self.chk_by_name.setVisible(False)
            return

        # Fetch fresh service object with full details (gifts)
        selected_service = self.combo_services.currentData()
        if selected_service:
            service = self.booking_service.get_service_details(selected_service.id)
            if not service:
                service = selected_service  # Fallback

            # Check flags
            self.chk_instant.setVisible(
                getattr(service, "allow_instant_delivery", False)
            )
            self.chk_instant.setChecked(False)

            self.chk_by_name.setVisible(getattr(service, "allow_by_name", False))
            self.chk_by_name.setChecked(False)

            # Load Gifts
            # Clear previous gifts
            while self.gifts_layout.count():
                child = self.gifts_layout.takeAt(0)
                if child.widget():
                    child.widget().deleteLater()

            if hasattr(service, "gifts") and service.gifts:
                self.grp_gifts.setVisible(True)

                # Group by Category
                gifts_by_cat = {}
                for sg in service.gifts:
                    if sg.gift_item:
                        cat_name = (
                            sg.gift_item.category.name
                            if sg.gift_item.category
                            else "أخرى"
                        )
                        if cat_name not in gifts_by_cat:
                            gifts_by_cat[cat_name] = []
                        gifts_by_cat[cat_name].append(sg.gift_item)

                # Create UI for each category
                for cat_name, items in gifts_by_cat.items():
                    # Category Label
                    lbl = QLabel(cat_name)
                    lbl.setStyleSheet(
                        f"color: {COLORS['primary']}; font-weight: bold; margin-top: 5px;"
                    )
                    self.gifts_layout.addWidget(lbl)

                    # Grid for items
                    grid_widget = QWidget()
                    grid = QGridLayout(grid_widget)
                    grid.setContentsMargins(0, 0, 0, 0)

                    row, col = 0, 0
                    for item in items:
                        chk = ModernCheckBox(item.name)
                        chk.setProperty("gift_id", item.id)
                        grid.addWidget(chk, row, col)
                        col += 1
                        if col > 3:  # 4 columns max
                            col = 0
                            row += 1

                    self.gifts_layout.addWidget(grid_widget)
            else:
                self.grp_gifts.setVisible(False)

    def add_service_to_table(self):
        if self.combo_services.currentIndex() < 0:
            return

        service = self.combo_services.currentData()
        price = service.price

        # Check Options
        is_female = False
        female_price = 0
        if self.chk_female.isVisible() and self.chk_female.isChecked():
            is_female = True
            female_price = self.current_category.female_photographer_price
            price += female_price

        is_instant = False
        instant_price = 0
        if self.chk_instant.isVisible() and self.chk_instant.isChecked():
            is_instant = True
            instant_price = getattr(service, "instant_delivery_price", 0)
            price += instant_price

        is_by_name = False
        by_name_price = 0
        if self.chk_by_name.isVisible() and self.chk_by_name.isChecked():
            is_by_name = True
            by_name_price = getattr(service, "by_name_price", 0)
            price += by_name_price

        row = self.table.rowCount()
        self.table.insertRow(row)

        # Name Column (Append options to name for display)
        display_name = service.name
        extras = []
        if is_female:
            extras.append("أنسة")
        if is_instant:
            extras.append("فوري")
        if is_by_name:
            extras.append("بالاسم")
        if extras:
            display_name += f" ({' + '.join(extras)})"

        # Collect Selected Gifts
        selected_gift_ids = []
        if self.grp_gifts.isVisible():
            # Find all checkboxes recursively
            checkboxes = self.grp_gifts.findChildren(QCheckBox)
            for chk in checkboxes:
                if chk.isChecked():
                    selected_gift_ids.append(chk.property("gift_id"))

        item_name = QTableWidgetItem(display_name)
        # Store metadata
        item_name.setData(
            Qt.UserRole,
            {
                "service_name": service.name,
                "with_female": is_female,
                "female_price": float(female_price),
                "is_instant": is_instant,
                "instant_price": float(instant_price),
                "is_by_name": is_by_name,
                "by_name_price": float(by_name_price),
                "gift_ids": selected_gift_ids,
            },
        )

        self.table.setItem(row, 0, item_name)
        self.table.setItem(row, 1, QTableWidgetItem(str(int(price))))
        self.table.setItem(row, 2, QTableWidgetItem("1"))  # Qty default 1
        self.table.setItem(row, 3, QTableWidgetItem(str(int(price))))

        # Delete Button
        btn_del = ModernButton("", icon_name="fa5s.trash", btn_type="danger")
        btn_del.setFixedSize(30, 30)
        btn_del.clicked.connect(self.delete_row_clicked)

        container = QWidget()
        l = QHBoxLayout(container)
        l.setContentsMargins(0, 0, 0, 0)
        l.setAlignment(Qt.AlignCenter)
        l.addWidget(btn_del)
        self.table.setCellWidget(row, 4, container)

        self.update_totals()

    def delete_row_clicked(self):
        btn = self.sender()
        if btn:
            pos = btn.parent().mapTo(self.table, btn.pos())
            index = self.table.indexAt(pos)
            if index.isValid():
                self.table.removeRow(index.row())
                self.update_totals()

    def update_totals(self):
        total = 0
        for i in range(self.table.rowCount()):
            try:
                price = float(self.table.item(i, 1).text())
                qty = int(self.table.item(i, 2).text())
                row_total = price * qty
                self.table.setItem(i, 3, QTableWidgetItem(str(int(row_total))))
                total += row_total
            except:
                pass

        self.lbl_total.setText(f"الإجمالي: {int(total)} ج.م")
        self.update_remaining()

    def update_remaining(self):
        try:
            total_str = (
                self.lbl_total.text()
                .replace("الإجمالي:", "")
                .replace("ج.م", "")
                .strip()
            )
            total = float(total_str)
            paid = self.spin_paid.value()
            rem = total - paid
            self.lbl_remaining.setText(f"المتبقي: {int(rem)} ج.م")
        except:
            pass

    def save_booking(self, print_invoice=False):
        client_name = self.inp_client.text()
        if not client_name:
            ToastNotification(
                self.window(), "خطأ", "يجب إدخال اسم العميل", "ERROR"
            ).show_toast()
            return

        if self.table.rowCount() == 0:
            ToastNotification(
                self.window(), "خطأ", "يجب إضافة خدمة واحدة على الأقل", "ERROR"
            ).show_toast()
            return

        # Collect Items
        items = []
        for i in range(self.table.rowCount()):
            item_widget = self.table.item(i, 0)
            data = item_widget.data(Qt.UserRole)

            price = float(self.table.item(i, 1).text())
            qty = int(self.table.item(i, 2).text())

            item_data = {
                "service_name": data["service_name"],
                "price": price,  # This is unit price including extras
                "qty": qty,
                "notes": "",
                "with_female": data.get("with_female", False),
                "female_price": data.get("female_price", 0),
                "is_instant": data.get("is_instant", False),
                "instant_price": data.get("instant_price", 0),
                "is_by_name": data.get("is_by_name", False),
                "by_name_price": data.get("by_name_price", 0),
                "gift_ids": data.get("gift_ids", []),
            }
            items.append(item_data)

        # Collect Extra Data
        extra_data = {}
        event_date = None
        event_time = None
        delivery_date = None

        if self.grp_event_details.isVisible():
            extra_data = {
                "groom": self.inp_groom.text(),
                "bride": self.inp_bride.text(),
                "address": self.inp_address.text(),
            }
            event_time = self.time_event.time().toString("hh:mm AP")
            delivery_date = self.date_delivery.date().toPyDate()
            event_date = self.date_event.date().toPyDate()

        # Prepare Data for Service
        booking_data = {
            "client_name": client_name,
            "phone": self.inp_phone.text(),
            "items": items,
            "paid_amount": self.spin_paid.value(),
            "event_date": event_date,
            "event_time": event_time,
            "delivery_date": delivery_date,
            "extra_data": extra_data,
            "user_name": "System",  # Should get from main window if possible, or service handles it
        }

        # Use Service
        if self.booking_service:
            success, result = self.booking_service.create_booking(booking_data)
            if success:
                order_id = result
                ToastNotification(
                    self.window(), "تم", "تم حفظ الحجز بنجاح", "SUCCESS"
                ).show_toast()
                self.booking_saved.emit()

                if print_invoice:
                    # Fetch order object for printing
                    order = self.booking_service.get_order_by_id(order_id)
                    if order:
                        self.printer.print_invoice(order)

                self.reset_form()
            else:
                ToastNotification(
                    self.window(), "خطأ", f"فشل الحفظ: {result}", "ERROR"
                ).show_toast()
        else:
            # Fallback (Should not happen if wired correctly)
            ToastNotification(
                self.window(), "خطأ", "Booking Service not initialized", "ERROR"
            ).show_toast()

    def reset_form(self):
        self.inp_client.clear()
        self.inp_phone.clear()
        self.table.setRowCount(0)
        self.spin_paid.setValue(0)
        self.lbl_total.setText("الإجمالي: 0 ج.م")
        self.lbl_remaining.setText("المتبقي: 0 ج.م")
        self.inp_groom.clear()
        self.inp_bride.clear()
        self.inp_address.clear()

    def refresh_data(self):
        """Called by MainWindow when switching to this page."""
        self.load_categories_combo()
        # Update date from TimeService
        current_date = self.finance_service.time_service.get_current_time().date()
        self.date_edit.setDate(QDate(current_date.year, current_date.month, current_date.day))

    def on_time_travel_toggled(self, is_active, current_time):
        """Update date picker when Time Travel is toggled."""
        current_date = current_time.date()
        self.date_edit.setDate(QDate(current_date.year, current_date.month, current_date.day))
