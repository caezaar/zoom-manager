from PyQt5.QtWidgets import QHeaderView, QTableWidgetItem
from PyQt5.QtCore import Qt
from .modern_table import ModernTableWidget

class RecentBookingsTable(ModernTableWidget):
    def __init__(self, parent=None):
        super().__init__(table_id="RecentBookings", parent=parent)
        self.setup_columns()
        self.setMinimumHeight(300)

    def setup_columns(self):
        headers = ["العميل", "التاريخ", "النوع", "الحالة", "المبلغ"]
        self.setColumnCount(len(headers))
        self.setHorizontalHeaderLabels(headers)
        
        # Adjust column modes
        header = self.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)      # Name
        header.setSectionResizeMode(1, QHeaderView.Stretch) # Date
        header.setSectionResizeMode(2, QHeaderView.Stretch) # Type
        header.setSectionResizeMode(3, QHeaderView.Stretch) # Status
        header.setSectionResizeMode(4, QHeaderView.Stretch) # Amount

    def load_data(self, orders):
        self.setRowCount(0)
        for order in orders:
            row = self.rowCount()
            self.insertRow(row)
            
            # 0. Customer Name (Use client_name)
            self.setItem(row, 0, QTableWidgetItem(order.client_name))
            
            # 1. Date
            date_str = order.event_date.strftime("%Y-%m-%d") if order.event_date else "-"
            self.setItem(row, 1, QTableWidgetItem(date_str))
            
            # 2. Type (Derive from items)
            event_type = "other"
            if order.items:
                for item in order.items:
                    name = item.service_name.lower()
                    if "زفاف" in name or "wedding" in name or "فرح" in name:
                        event_type = "wedding"
                        break
                    if "فيديو" in name or "video" in name:
                        event_type = "video"
                        break
                    if "خطوبة" in name or "engagement" in name:
                        event_type = "engagement"
                        break

            type_map = {
                "wedding": "زفاف",
                "video": "فيديو",
                "engagement": "خطوبة",
                "other": "أخرى"
            }
            type_str = type_map.get(event_type, "أخرى")
            self.setItem(row, 2, QTableWidgetItem(type_str))
            
            # 3. Status
            status_map = {
                "pending": "قيد الانتظار",
                "completed": "مكتمل",
                "delivered": "تم التسليم",
                "cancelled": "ملغي"
            }
            status_str = status_map.get(order.status, order.status)
            item_status = QTableWidgetItem(status_str)
            # Optional: Color code status
            if order.status == "delivered":
                item_status.setForeground(Qt.darkGreen)
            elif order.status == "pending":
                item_status.setForeground(Qt.darkYellow)
            self.setItem(row, 3, item_status)
            
            # 4. Amount
            self.setItem(row, 4, QTableWidgetItem(f"{int(order.total_price)} ج.م"))
