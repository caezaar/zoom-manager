from PyQt5.QtWidgets import QTabWidget
from PyQt5.QtCore import Qt, QDate, pyqtSignal
import qtawesome as qta
from qfluentwidgets import (
    PushButton,
    PrimaryPushButton,
    LineEdit,
    CheckBox,
    ComboBox,
    DateEdit,
    SpinBox,
    DoubleSpinBox,
    FluentIcon as FIF
)
from ..styles import COLORS, FONT_FAMILY


def ModernButton(text, icon_name=None, btn_type="primary", parent=None):
    """
    Factory function to create a Fluent PushButton with Modern styling.
    """
    # Choose class based on type
    cls = PrimaryPushButton if btn_type == "primary" else PushButton
    
    # Create instance
    btn = cls(text, parent)
    btn.setCursor(Qt.PointingHandCursor)
    
    if icon_name:
        # Use qtawesome for consistency with existing icons
        # White icon for primary (filled), black/theme for standard?
        # PrimaryPushButton usually has white text, so white icon is good.
        # Standard PushButton might need dark icon.
        icon_color = "white" if btn_type == "primary" else "black"
        btn.setIcon(qta.icon(icon_name, color=icon_color))
        
    return btn


class ClickableLineEdit(LineEdit):
    clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setReadOnly(True)
        self.setCursor(Qt.PointingHandCursor)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)


class ModernDateEdit(DateEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setDate(QDate.currentDate())
        self.setFixedHeight(33)


class ModernSpinBox(SpinBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(33)


class ModernDoubleSpinBox(DoubleSpinBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(33)


class ModernComboBox(ComboBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(33)


class ModernLineEdit(LineEdit):
    def __init__(self, placeholder="", parent=None):
        super().__init__(parent)
        self.setPlaceholderText(placeholder)
        self.setFixedHeight(33)


class ModernCheckBox(CheckBox):
    def __init__(self, text="", parent=None):
        super().__init__(parent=parent)
        self.setText(text)
        self.setCursor(Qt.PointingHandCursor)


class ModernTabWidget(QTabWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(
            f"""
            QTabWidget::pane {{ 
                border: 1px solid {COLORS['border']}; 
                background: white; 
                border-radius: 8px; 
            }}
            QTabBar::tab {{ 
                background: #f1f1f1; 
                padding: 10px 35px; 
                margin-right: 2px; 
                border-top-left-radius: 4px; 
                border-top-right-radius: 4px; 
                font-family: '{FONT_FAMILY}';
                font-size: 14px;
            }}
            QTabBar::tab:selected {{ 
                background: white; 
                border-bottom: 2px solid {COLORS['primary']}; 
                color: {COLORS['primary']}; 
            }}
            QTabBar::tab:hover {{ 
                background: #e9ecef; 
            }}
        """
        )
