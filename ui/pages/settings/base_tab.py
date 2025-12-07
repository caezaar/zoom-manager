from PyQt5.QtWidgets import QWidget, QFrame, QVBoxLayout, QLabel
from ui.styles import COLORS
from ui.components.toast import ToastNotification


class BaseSettingsTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

    def create_group(self, title):
        group = QFrame()
        group.setStyleSheet(
            f"""
            QFrame {{
                border: 1px solid {COLORS['border']};
                border-radius: 8px;
                background-color: #f9f9f9;
            }}
        """
        )
        l = QVBoxLayout(group)
        lbl = QLabel(title)
        lbl.setStyleSheet(
            f"font-size: 16px; font-weight: bold; color: {COLORS['primary']}; margin-bottom: 10px;"
        )
        l.addWidget(lbl)
        return group

    def show_toast(self, title, message, type_):
        ToastNotification(self.window(), title, message, type_).show_toast()
