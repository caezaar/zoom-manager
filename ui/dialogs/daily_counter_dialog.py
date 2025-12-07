from PyQt5.QtWidgets import QHBoxLayout, QLabel, QFrame, QTableWidgetItem
from PyQt5.QtCore import Qt
from ui.styles import COLORS
from ui.components.modern import ModernButton
from ui.widgets.modern_table import ModernTableWidget
from .modern_dialog import ModernDialog


class DailyCounterDialog(ModernDialog):
    def __init__(self, booking_service, target_date, parent=None):
        super().__init__(
            f"تقرير الخدمات اليومي - {target_date}", parent, width=600, height=500
        )
        self.booking_service = booking_service
        self.target_date = target_date

        self.init_ui()

    def init_ui(self):
        # Header
        header = QLabel("ملخص الخدمات اليومية")
        header.setStyleSheet(
            f"font-size: 20px; font-weight: bold; color: {COLORS['primary']};"
        )
        header.setAlignment(Qt.AlignCenter)
        self.body_layout.addWidget(header)

        date_lbl = QLabel(f"التاريخ: {self.target_date}")
        date_lbl.setStyleSheet("font-size: 14px; color: #666;")
        date_lbl.setAlignment(Qt.AlignCenter)
        self.body_layout.addWidget(date_lbl)

        # Table
        self.table = ModernTableWidget(table_id="DailyReport")
        self.table.set_columns(["الخدمة", "العدد", "إجمالي السعر"])
        self.body_layout.addWidget(self.table)

        # Totals Area
        self.total_frame = QFrame()
        self.total_frame.setStyleSheet(
            "background-color: #f8f9fa; border-radius: 8px; padding: 10px;"
        )
        t_layout = QHBoxLayout(self.total_frame)

        self.lbl_total_count = QLabel("إجمالي الخدمات: 0")
        self.lbl_total_count.setStyleSheet("font-weight: bold; font-size: 14px;")
        t_layout.addWidget(self.lbl_total_count)

        t_layout.addStretch()

        self.lbl_total_money = QLabel("إجمالي الدخل: 0 ج.م")
        self.lbl_total_money.setStyleSheet(
            f"font-weight: bold; font-size: 16px; color: {COLORS['success']};"
        )
        t_layout.addWidget(self.lbl_total_money)

        self.body_layout.addWidget(self.total_frame)

        # Close Button (in footer)
        btn_close = ModernButton(
            " إغلاق ", icon_name="fa5s.times", btn_type="secondary"
        )
        btn_close.clicked.connect(self.accept)
        self.footer_layout.addStretch()
        self.footer_layout.addWidget(btn_close)
        self.footer_layout.addStretch()

        self.load_data()

    def load_data(self):
        data = self.booking_service.get_daily_service_counts(self.target_date)

        self.table.setRowCount(0)
        total_qty = 0
        total_price = 0

        # Sort by Service Name (since category is hidden, maybe just alpha sort?)
        # Or keep category sort but don't show it.
        data.sort(key=lambda x: (x["category_name"], x["service_name"]))

        for i, item in enumerate(data):
            self.table.insertRow(i)
            self.table.setItem(i, 0, QTableWidgetItem(item["service_name"]))
            self.table.setItem(i, 1, QTableWidgetItem(str(item["count"])))
            self.table.setItem(i, 2, QTableWidgetItem(f"{item['total_price']:.2f}"))

            total_qty += item["count"]
            total_price += item["total_price"]

        self.lbl_total_count.setText(f"إجمالي الخدمات: {total_qty}")
        self.lbl_total_money.setText(f"إجمالي الدخل: {total_price:,.2f} ج.م")
