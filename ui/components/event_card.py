from PyQt5.QtWidgets import (
    QFrame,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QGraphicsDropShadowEffect,
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QColor
import qtawesome as qta


class EventCard(QFrame):
    details_clicked = pyqtSignal(object)  # Emits the event object or ID

    def __init__(self, event, parent=None, style_type="default", title="مناسبات قادمة"):
        super().__init__(parent)
        self.event = event
        self.setMinimumSize(200, 140)  # Flexible width
        self.setSizePolicy(1, 1)  # Minimum, Minimum

        # Gradients
        gradients = {
            "default": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #6a11cb, stop:1 #2575fc)",
            "wedding": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #8E2DE2, stop:1 #4A00E0)",  # Purple
            "video": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #ff9966, stop:1 #ff5e62)",  # Orange/Red
        }
        bg = gradients.get(style_type, gradients["default"])

        # Special Gradient Background
        self.setStyleSheet(
            f"""
            QFrame {{
                background: {bg};
                border-radius: 15px;
                color: white;
            }}
        """
        )

        # Shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setOffset(0, 5)
        shadow.setColor(QColor(0, 0, 0, 80))
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        # Header: Icon + Type
        header = QHBoxLayout()
        icon = QLabel()
        icon.setPixmap(qta.icon("fa5s.calendar-alt", color="white").pixmap(24, 24))
        icon.setStyleSheet("background: transparent;")

        lbl_type = QLabel(title)
        lbl_type.setStyleSheet(
            "font-size: 12px; font-weight: bold; color: #e0e0e0; background: transparent;"
        )

        header.addWidget(icon)
        header.addWidget(lbl_type)
        header.addStretch()
        layout.addLayout(header)

        # Content: Name & Date
        lbl_name = QLabel(event.client_name)
        lbl_name.setStyleSheet(
            "font-size: 18px; font-weight: bold; margin-top: 5px; background: transparent;"
        )
        lbl_name.setWordWrap(True)
        layout.addWidget(lbl_name)

        date_str = event.event_date.strftime("%Y-%m-%d")
        lbl_date = QLabel(f"📅 {date_str}")
        lbl_date.setStyleSheet(
            "font-size: 14px; color: #f0f0f0; background: transparent;"
        )
        layout.addWidget(lbl_date)

        layout.addStretch()

        # Footer: Details Button
        btn_details = QPushButton(" التفاصيل ")
        btn_details.setStyleSheet(
            """
            QPushButton {
                background-color: rgba(255, 255, 255, 0.2);
                border: 1px solid rgba(255, 255, 255, 0.4);
                border-radius: 15px;
                color: white;
                font-weight: bold;
                padding: 5px 15px;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.3);
            }
        """
        )
        btn_details.setCursor(Qt.PointingHandCursor)
        btn_details.clicked.connect(lambda: self.details_clicked.emit(self.event))

        footer = QHBoxLayout()
        footer.addStretch()
        footer.addWidget(btn_details)
        layout.addLayout(footer)
