from PyQt5.QtWidgets import (
    QWidget,
    QLabel,
    QHBoxLayout,
    QGraphicsOpacityEffect,
    QPushButton,
    QVBoxLayout,
    QFrame,
    QGraphicsDropShadowEffect,
)
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QColor
import qtawesome as qta


class ToastNotification(QWidget):
    def __init__(self, parent, title, message, type_or_icon="INFO", color=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.SubWindow)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)

        # Map types to icons and colors
        types = {
            "SUCCESS": ("fa5s.check-circle", "#28a745"),
            "ERROR": ("fa5s.times-circle", "#dc3545"),
            "WARNING": ("fa5s.exclamation-triangle", "#ffc107"),
            "INFO": ("fa5s.info-circle", "#17a2b8"),
        }

        if type_or_icon in types:
            icon_name, default_color = types[type_or_icon]
            final_color = color if color else default_color
        else:
            # Fallback if it's a raw icon name
            icon_name = type_or_icon
            final_color = color if color else "#333"

        # Main layout for the widget (transparent)
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)  # Space for shadow

        # Container Frame (Visible background)
        self.container = QFrame()
        self.container.setObjectName("ToastContainer")
        self.container.setStyleSheet(
            """
            QFrame#ToastContainer {
                background-color: #333333;
                color: white;
                border-radius: 10px;
                border: 1px solid #444;
            }
            QLabel { background: transparent; color: white; }
        """
        )

        # Layout inside the container
        layout = QHBoxLayout(self.container)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(15)

        # Icon
        lbl_icon = QLabel()
        lbl_icon.setPixmap(qta.icon(icon_name, color=final_color).pixmap(32, 32))
        layout.addWidget(lbl_icon)

        # Text Container
        text_widget = QWidget()
        text_widget.setStyleSheet("background: transparent; border: none;")
        text_layout = QVBoxLayout(text_widget)
        text_layout.setContentsMargins(0, 0, 0, 0)
        text_layout.setSpacing(2)

        lbl_title = QLabel(title)
        lbl_title.setStyleSheet("font-weight: bold; font-size: 14px; border: none;")
        text_layout.addWidget(lbl_title)

        lbl_msg = QLabel(message)
        lbl_msg.setStyleSheet("font-size: 12px; color: #ddd; border: none;")
        text_layout.addWidget(lbl_msg)

        layout.addWidget(text_widget)

        # Close Button
        btn_close = QPushButton()
        btn_close.setIcon(qta.icon("fa5s.times", color="#aaa"))
        btn_close.setFlat(True)
        btn_close.setFixedSize(20, 20)
        btn_close.setCursor(Qt.PointingHandCursor)
        btn_close.clicked.connect(self.close_toast)
        btn_close.setStyleSheet("border: none; background: transparent;")
        layout.addWidget(btn_close, alignment=Qt.AlignTop)

        # Add container to main layout
        main_layout.addWidget(self.container)

        # Shadow on the Container
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 100))
        shadow.setOffset(0, 5)
        self.container.setGraphicsEffect(shadow)

        # Animation Setup (Fade the whole widget)
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        self.opacity_effect.setOpacity(0)

        self.anim = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.anim.setDuration(500)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)

        # Auto Close Timer
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.fade_out)

    def show_toast(self, duration=3000):
        self.adjustSize()
        # Center on parent
        if self.parent():
            parent_rect = self.parent().rect()
            x = (parent_rect.width() - self.width()) // 2
            y = (parent_rect.height() - self.height()) // 2
            self.move(x, y)

        self.show()
        self.raise_()

        self.anim.setStartValue(0)
        self.anim.setEndValue(1)
        self.anim.start()

        self.timer.start(duration)

    def fade_out(self):
        self.anim.setStartValue(1)
        self.anim.setEndValue(0)
        self.anim.finished.connect(self.close)
        self.anim.start()

    def close_toast(self):
        self.timer.stop()
        self.fade_out()
