from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QFrame,
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QColor, QIcon
from ..components.modern import ModernButton
import datetime


class ActivityItemWidget(QWidget):
    def __init__(self, item_data):
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)

        # Icon based on type
        icon_label = QLabel()
        if item_data["type"] == "payment":
            icon_label.setText("💰")  # Or use an icon
            icon_label.setStyleSheet("color: #28a745; font-size: 16px;")
        else:
            icon_label.setText("🚚")
            icon_label.setStyleSheet("color: #0078d7; font-size: 16px;")
        
        layout.addWidget(icon_label)

        # Details
        details_layout = QVBoxLayout()
        client_label = QLabel(item_data["client_name"])
        client_label.setStyleSheet("font-weight: bold;")
        
        info_label = QLabel(item_data["details"])
        info_label.setStyleSheet("color: gray; font-size: 11px;")
        
        details_layout.addWidget(client_label)
        details_layout.addWidget(info_label)
        layout.addLayout(details_layout)
        
        layout.addStretch()
        
        # Time
        time_obj = item_data["time"]
        if isinstance(time_obj, datetime.datetime):
            time_str = time_obj.strftime("%I:%M %p")
        else:
            time_str = str(time_obj)
            
        time_label = QLabel(time_str)
        time_label.setStyleSheet("color: gray; font-size: 10px;")
        layout.addWidget(time_label)


class DailyActivityWidget(QWidget):
    order_clicked = pyqtSignal(int)
    more_clicked = pyqtSignal()

    def __init__(self):
        super().__init__()
        # self.setObjectName("Card")  # Removed to allow parent styling
        self.setMinimumWidth(250)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("النشاط اليومي")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        btn_more = ModernButton("المزيد", btn_type="text")
        btn_more.clicked.connect(self.more_clicked.emit)
        header_layout.addWidget(btn_more)
        
        layout.addLayout(header_layout)
        
        # List
        self.list_widget = QListWidget()
        self.list_widget.setFrameShape(QFrame.NoFrame)
        self.list_widget.setStyleSheet("background: transparent;")
        self.list_widget.itemClicked.connect(self.on_item_clicked)
        layout.addWidget(self.list_widget)

    def load_data(self, activity_list):
        self.list_widget.clear()
        # Show only last 5
        for item in activity_list[:5]:
            widget = ActivityItemWidget(item)
            
            list_item = QListWidgetItem(self.list_widget)
            list_item.setSizeHint(widget.sizeHint())
            list_item.setData(Qt.UserRole, item["order_id"])
            
            self.list_widget.addItem(list_item)
            self.list_widget.setItemWidget(list_item, widget)

    def on_item_clicked(self, item):
        order_id = item.data(Qt.UserRole)
        if order_id:
            self.order_clicked.emit(order_id)
