from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidgetItem,
    QHeaderView,
    QFrame,
    QDateEdit,
    QDialog,
)
from PyQt5.QtCore import Qt, QDate, QSize
import qtawesome as qta
from .styles import COLORS
from .dialogs import OrderDetailsDialog
from .widgets.modern_table import ModernTableWidget


class ReviewPage(QWidget):
    def __init__(self, booking_service, finance_service, current_user=None):
        super().__init__()
        self.booking_service = booking_service
        self.finance_service = finance_service
        self.current_user = current_user
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Header / Filters
        header = QFrame()
        header.setObjectName("Card")
        header.setStyleSheet(
            f"""
            #Card {{ 
                background-color: {COLORS['panel']}; 
                border-radius: 10px; 
                border: 1px solid {COLORS['border']};
            }}
            QPushButton {{
                background-color: #ffffff;
                border: 1px solid #ced4da;
                border-radius: 20px;
                padding: 8px 20px;
                color: #495057;
                font-weight: bold;
                font-size: 13px;
            }}
            QPushButton:checked {{
                background-color: {COLORS['primary']};
                color: white;
                border: 1px solid {COLORS['primary']};
            }}
            QPushButton:hover:!checked {{
                background-color: #e9ecef;
                border-color: #adb5bd;
            }}
        """
        )

        hl = QHBoxLayout(header)
        hl.setContentsMargins(15, 15, 15, 15)
        hl.setSpacing(10)

        lbl_filter = QLabel("فترة المراجعة:")
        lbl_filter.setStyleSheet(
            f"font-weight: bold; font-size: 14px; color: {COLORS['text']};"
        )
        hl.addWidget(lbl_filter)

        self.btn_10 = QPushButton("آخر 10 أيام")
        self.btn_10.setCheckable(True)
        self.btn_10.setChecked(True)
        self.btn_10.setCursor(Qt.PointingHandCursor)
        self.btn_10.clicked.connect(lambda: self.filter_days(10))
        hl.addWidget(self.btn_10)

        self.btn_20 = QPushButton("آخر 20 يوم")
        self.btn_20.setCheckable(True)
        self.btn_20.setCursor(Qt.PointingHandCursor)
        self.btn_20.clicked.connect(lambda: self.filter_days(20))
        hl.addWidget(self.btn_20)

        self.btn_30 = QPushButton("آخر 30 يوم")
        self.btn_30.setCheckable(True)
        self.btn_30.setCursor(Qt.PointingHandCursor)
        self.btn_30.clicked.connect(lambda: self.filter_days(30))
        hl.addWidget(self.btn_30)

        self.btn_custom = QPushButton("تاريخ مخصص")
        self.btn_custom.setCheckable(True)
        self.btn_custom.setCursor(Qt.PointingHandCursor)
        self.btn_custom.clicked.connect(self.enable_custom_date)
        hl.addWidget(self.btn_custom)

        # Separator
        line = QFrame()
        line.setFrameShape(QFrame.VLine)
        line.setFrameShadow(QFrame.Sunken)
        hl.addWidget(line)

        self.date_from = QDateEdit(QDate.currentDate().addDays(-7))
        self.date_from.setCalendarPopup(True)
        self.date_from.setEnabled(False)
        self.date_from.setStyleSheet(
            "QDateEdit { border: 1px solid #ccc; border-radius: 5px; padding: 5px; }"
        )
        hl.addWidget(QLabel("من:"))
        hl.addWidget(self.date_from)

        self.date_to = QDateEdit(QDate.currentDate())
        self.date_to.setCalendarPopup(True)
        self.date_to.setEnabled(False)
        self.date_to.setStyleSheet(
            "QDateEdit { border: 1px solid #ccc; border-radius: 5px; padding: 5px; }"
        )
        hl.addWidget(QLabel("إلى:"))
        hl.addWidget(self.date_to)

        btn_apply = QPushButton("تطبيق")
        btn_apply.setCursor(Qt.PointingHandCursor)
        btn_apply.setStyleSheet(
            f"background-color: {COLORS['secondary']}; color: white; border: none; border-radius: 5px;"
        )
        btn_apply.clicked.connect(self.apply_custom_filter)
        hl.addWidget(btn_apply)

        hl.addStretch()

        layout.addWidget(header)

        # Table
        self.table = ModernTableWidget(table_id="Review_Table")
        # self.table.setEditTriggers(QAbstractItemView.NoEditTriggers) # Handled by ModernTableWidget
        # self.table.setSelectionBehavior(QAbstractItemView.SelectRows) # Handled by ModernTableWidget
        # self.table.setAlternatingRowColors(True) # Handled by ModernTableWidget

        # Configure Columns
        config = {
            0: QHeaderView.Stretch,  # ID
            1: QHeaderView.Stretch,  # Client (Takes all remaining space)
            2: 120,  # Phone (Fixed)
            3: 100,  # Date (Fixed)
            4: 100,  # Remaining (Fixed)
            5: 150,  # Actions (Fixed)
        }
        self.table.set_columns(
            ["#", "العميل", "الهاتف", "التاريخ", "المتبقي", "إجراءات"],
            column_config=config,
        )
        self.table.set_row_config(height=55, interactive=True)

        self.table.doubleClicked.connect(self.open_details_row)

        layout.addWidget(self.table)

        # self.filter_days(10) # Removed for lazy loading

    def filter_days(self, days):
        self.reset_btns()
        if days == 10:
            self.btn_10.setChecked(True)
        elif days == 20:
            self.btn_20.setChecked(True)
        elif days == 30:
            self.btn_30.setChecked(True)

        self.date_from.setEnabled(False)
        self.date_to.setEnabled(False)

        orders = self.booking_service.get_unpaid_orders(days=days)
        self.populate_table(orders)

    def enable_custom_date(self):
        self.reset_btns()
        self.btn_custom.setChecked(True)
        self.date_from.setEnabled(True)
        self.date_to.setEnabled(True)

    def apply_custom_filter(self):
        if not self.btn_custom.isChecked():
            return
        d_from = self.date_from.date().toPyDate()
        d_to = self.date_to.date().toPyDate()
        orders = self.booking_service.get_unpaid_orders(start_date=d_from, end_date=d_to)
        self.populate_table(orders)

    def reset_btns(self):
        self.btn_10.setChecked(False)
        self.btn_20.setChecked(False)
        self.btn_30.setChecked(False)
        self.btn_custom.setChecked(False)

    def populate_table(self, orders):
        self.table.setRowCount(0)
        for i, o in enumerate(orders):
            self.table.insertRow(i)
            self.table.setItem(i, 0, QTableWidgetItem(str(o.id)))
            self.table.setItem(i, 1, QTableWidgetItem(o.client_name))
            self.table.setItem(i, 2, QTableWidgetItem(o.phone))
            self.table.setItem(
                i, 3, QTableWidgetItem(o.order_date.strftime("%Y-%m-%d"))
            )

            rem_item = QTableWidgetItem(str(int(o.remaining_amount)))
            rem_item.setForeground(Qt.red)
            self.table.setItem(i, 4, rem_item)

            btn = QPushButton(" عرض / تسديد ")
            btn.setIcon(qta.icon("fa5s.money-bill-wave", color="white"))
            btn.setIconSize(QSize(18, 18))
            btn.setStyleSheet(
                f"background-color: {COLORS['success']}; color: white; border-radius: 8px; padding: 8px 15px; font-weight: bold; font-size: 13px;"
            )
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda _, oid=o.id: self.open_details(oid))

            container = QWidget()
            l = QHBoxLayout(container)
            l.setContentsMargins(5, 5, 5, 5)
            l.setAlignment(Qt.AlignCenter)
            l.addWidget(btn)
            self.table.setCellWidget(i, 5, container)

    def open_details_row(self):
        row = self.table.currentRow()
        if row >= 0:
            oid = self.table.item(row, 0).text()
            self.open_details(oid)

    def open_details(self, order_id):
        order = self.booking_service.get_order_by_id(order_id)
        if order:
            dialog = OrderDetailsDialog(
                order, self.booking_service, self.finance_service, self.current_user, self
            )
            if dialog.exec_() == QDialog.Accepted:
                # Refresh current view
                if self.btn_10.isChecked():
                    self.filter_days(10)
                elif self.btn_20.isChecked():
                    self.filter_days(20)
                elif self.btn_30.isChecked():
                    self.filter_days(30)
                else:
                    self.apply_custom_filter()
