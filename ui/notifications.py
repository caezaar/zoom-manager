from PyQt5.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout,
    QGraphicsOpacityEffect,
    QHBoxLayout,
    QFrame,
    QGraphicsDropShadowEffect,
)
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint
from PyQt5.QtGui import QColor
import qtawesome as qta


class ToastNotification(QWidget):
    """
    A modern, glassmorphism-style notification widget.
    """

    SUCCESS = "#2ecc71"
    WARNING = "#f39c12"
    ERROR = "#e74c3c"
    INFO = "#3498db"

    def __init__(
        self,
        parent,
        title,
        message,
        icon_name="fa5s.info-circle",
        color=INFO,
        duration=4000,
    ):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)

        self.duration = duration

        # Main Container (Card)
        self.card = QFrame(self)
        self.card.setGeometry(5, 5, 340, 90)
        self.card.setStyleSheet(
            f"""
            QFrame {{
                background-color: rgba(255, 255, 255, 245);
                border-radius: 12px;
                border: 1px solid rgba(200, 200, 200, 100);
                border-left: 6px solid {color};
            }}
        """
        )

        # Shadow Effect
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(5)
        shadow.setColor(QColor(0, 0, 0, 40))
        self.card.setGraphicsEffect(shadow)

        # Layout
        layout = QHBoxLayout(self.card)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)

        # Icon
        lbl_icon = QLabel()
        lbl_icon.setPixmap(qta.icon(icon_name, color=color).pixmap(32, 32))
        lbl_icon.setStyleSheet("background: transparent; border: none;")
        layout.addWidget(lbl_icon)

        # Text Container
        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)

        lbl_title = QLabel(title)
        lbl_title.setStyleSheet(
            "color: #333; font-weight: bold; font-size: 14px; background: transparent; border: none;"
        )
        text_layout.addWidget(lbl_title)

        lbl_msg = QLabel(message)
        lbl_msg.setStyleSheet(
            "color: #666; font-size: 12px; background: transparent; border: none;"
        )
        lbl_msg.setWordWrap(True)
        text_layout.addWidget(lbl_msg)

        layout.addLayout(text_layout)
        layout.addStretch()

        # Resize widget to fit card + shadow margin
        self.setFixedSize(360, 110)

        # Animation Setup
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)

        self.anim_in = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.anim_in.setDuration(400)
        self.anim_in.setStartValue(0)
        self.anim_in.setEndValue(1)
        self.anim_in.setEasingCurve(QEasingCurve.OutBack)

        self.anim_out = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.anim_out.setDuration(400)
        self.anim_out.setStartValue(1)
        self.anim_out.setEndValue(0)
        self.anim_out.setEasingCurve(QEasingCurve.InBack)
        self.anim_out.finished.connect(self.close)

        # Timer
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.fade_out)

    def show_toast(self):
        self.show()
        self.anim_in.start()
        self.timer.start(self.duration)

    def fade_out(self):
        self.anim_out.start()


class NotificationManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(NotificationManager, cls).__new__(cls)
            cls._instance.active_notifications = []
        return cls._instance

    def show(self, parent, title, message, type="INFO"):
        color = ToastNotification.INFO
        icon = "fa5s.info-circle"

        if type == "SUCCESS":
            color = ToastNotification.SUCCESS
            icon = "fa5s.check-circle"
        elif type == "WARNING":
            color = ToastNotification.WARNING
            icon = "fa5s.exclamation-triangle"
        elif type == "ERROR":
            color = ToastNotification.ERROR
            icon = "fa5s.times-circle"

        # Store in history
        import datetime

        timestamp = datetime.datetime.now().strftime("%I:%M %p")
        self.active_notifications.insert(
            0, {"title": title, "message": message, "type": type, "time": timestamp}
        )
        # Keep only last 20
        if len(self.active_notifications) > 20:
            self.active_notifications.pop()

        toast = ToastNotification(parent, title, message, icon, color)

        # Position: Bottom Right with stacking
        # Position: Bottom Right relative to the Main Window
        if parent:
            # Get the top-level window (MainWindow)
            main_window = parent.window()

            # Get global coordinates of the top-left corner of the main window
            top_left = main_window.mapToGlobal(QPoint(0, 0))

            # Calculate position (Bottom Right with margin)
            # RTL Note: If layout direction is RTL, x calculation might need adjustment if we want it on the left.
            # But usually notifications are bottom-right regardless.
            # Let's stick to Bottom Right.

            x = top_left.x() + main_window.width() - toast.width() - 20
            y = top_left.y() + main_window.height() - toast.height() - 20

            toast.move(x, y)

        toast.show_toast()

    def get_history(self):
        return self.active_notifications
