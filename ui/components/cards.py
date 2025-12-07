from PyQt5.QtWidgets import QFrame, QVBoxLayout, QLabel
from PyQt5.QtCore import Qt


class StatCard(QFrame):
    def __init__(self, title, value, color, parent=None):
        super().__init__(parent)
        self.setStyleSheet(
            f"""
            QFrame {{
                background-color: {color};
                border-radius: 10px;
            }}
        """
        )
        self.setFixedHeight(100)
        self.setMinimumWidth(220)

        layout = QVBoxLayout(self)

        lbl_title = QLabel(title)
        lbl_title.setStyleSheet(
            "color: rgba(255, 255, 255, 0.8); font-size: 14px; font-weight: bold;"
        )
        layout.addWidget(lbl_title)

        self.lbl_value = QLabel(value)
        self.lbl_value.setStyleSheet(
            "color: white; font-size: 24px; font-weight: bold;"
        )
        self.lbl_value.setAlignment(Qt.AlignRight)
        layout.addWidget(self.lbl_value)

    def set_value(self, value):
        self.lbl_value.setText(str(value))
