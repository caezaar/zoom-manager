from PyQt5.QtWidgets import (
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QPushButton,
)
from PyQt5.QtCore import Qt
from ..components.modern import ModernButton
from .modern_dialog import ModernDialog
import datetime


class DailyActivityDialog(ModernDialog):
    def __init__(self, booking_service, parent=None):
        super().__init__("سجل النشاط اليومي", parent, width=800, height=600)
        self.booking_service = booking_service
        
        # Data
        self.full_data = []
        self.current_page = 0
        self.items_per_page = 10
        
        self.init_ui()
        self.load_data()

    def init_ui(self):
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["الوقت", "النوع", "العميل", "التفاصيل", "عرض"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.body_layout.addWidget(self.table)
        
        # Pagination Controls
        pagination_layout = QHBoxLayout()
        
        self.btn_prev = ModernButton("السابق", btn_type="secondary")
        self.btn_prev.clicked.connect(self.prev_page)
        
        self.lbl_page = QLabel("صفحة 1")
        
        self.btn_next = ModernButton("التالي", btn_type="secondary")
        self.btn_next.clicked.connect(self.next_page)
        
        pagination_layout.addStretch()
        pagination_layout.addWidget(self.btn_prev)
        pagination_layout.addWidget(self.lbl_page)
        pagination_layout.addWidget(self.btn_next)
        pagination_layout.addStretch()
        
        self.body_layout.addLayout(pagination_layout)

    def load_data(self):
        today = datetime.date.today()
        self.full_data = self.booking_service.get_daily_activity(today)
        self.update_table()

    def update_table(self):
        self.table.setRowCount(0)
        
        start = self.current_page * self.items_per_page
        end = start + self.items_per_page
        page_items = self.full_data[start:end]
        
        self.table.setRowCount(len(page_items))
        
        for i, item in enumerate(page_items):
            # Time
            time_obj = item["time"]
            if isinstance(time_obj, datetime.datetime):
                # If time is 00:00 (min time), show only date or empty if today
                if time_obj.time() == datetime.time.min:
                     time_str = "-"
                else:
                    time_str = time_obj.strftime("%I:%M %p")
            else:
                time_str = str(time_obj)
            
            # Type
            type_str = "تسليم" if item["type"] == "delivered" else "دفع"
            
            self.table.setItem(i, 0, QTableWidgetItem(time_str))
            self.table.setItem(i, 1, QTableWidgetItem(type_str))
            self.table.setItem(i, 2, QTableWidgetItem(item["client_name"]))
            self.table.setItem(i, 3, QTableWidgetItem(item["details"]))
            
            # Action Button
            btn_view = QPushButton("عرض")
            btn_view.setCursor(Qt.PointingHandCursor)
            # Use lambda with default arg to capture current item
            btn_view.clicked.connect(lambda checked, oid=item["order_id"]: self.open_details(oid))
            self.table.setCellWidget(i, 4, btn_view)

        # Update controls
        total_pages = (len(self.full_data) + self.items_per_page - 1) // self.items_per_page
        if total_pages == 0: total_pages = 1
        
        self.lbl_page.setText(f"صفحة {self.current_page + 1} من {total_pages}")
        self.btn_prev.setEnabled(self.current_page > 0)
        self.btn_next.setEnabled(self.current_page < total_pages - 1)

    def prev_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.update_table()

    def next_page(self):
        total_pages = (len(self.full_data) + self.items_per_page - 1) // self.items_per_page
        if self.current_page < total_pages - 1:
            self.current_page += 1
            self.update_table()

    def open_details(self, order_id):
        # We need to call the parent's open_details or emit a signal
        # Since we passed parent as HomePage (presumably), we can try to call it
        # But better to emit signal or use parent method if known
        if self.parent() and hasattr(self.parent(), "open_details"):
            self.parent().open_details(order_id)
