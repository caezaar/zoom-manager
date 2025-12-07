from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QProgressBar,
    QGraphicsDropShadowEffect,
    QFrame,
    QHBoxLayout,
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QColor
import qtawesome as qta


class SplashScreen(QWidget):
    finished = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(750, 450)

        # Main Container
        self.container = QFrame(self)
        self.container.setGeometry(10, 10, 730, 430)
        self.container.setStyleSheet(
            """
            QFrame {
                background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:1, stop:0 #1a1c20, stop:1 #2c3e50);
                border-radius: 15px;
                border: 1px solid #34495e;
            }
        """
        )

        # Shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(40)
        shadow.setXOffset(0)
        shadow.setYOffset(10)
        shadow.setColor(QColor(0, 0, 0, 120))
        self.container.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self.container)
        layout.setContentsMargins(0, 0, 0, 0)

        # Top Section (Logo & Title)
        top_layout = QVBoxLayout()
        top_layout.setContentsMargins(0, 60, 0, 20)
        top_layout.setAlignment(Qt.AlignCenter)

        # Logo
        lbl_icon = QLabel()
        lbl_icon.setPixmap(qta.icon("fa5s.layer-group", color="#00d2ff").pixmap(90, 90))
        lbl_icon.setAlignment(Qt.AlignCenter)
        top_layout.addWidget(lbl_icon)

        # Title
        lbl_title = QLabel("Z-Manager")
        lbl_title.setAlignment(Qt.AlignCenter)
        lbl_title.setStyleSheet(
            """
            color: white; 
            font-size: 48px; 
            font-weight: bold; 
            font-family: 'Segoe UI', sans-serif;
            letter-spacing: 2px;
            margin-top: 10px;
        """
        )
        top_layout.addWidget(lbl_title)

        # Subtitle
        lbl_sub = QLabel("Professional Studio Management System")
        lbl_sub.setAlignment(Qt.AlignCenter)
        lbl_sub.setStyleSheet(
            """
            color: #b0bec5; 
            font-size: 16px; 
            letter-spacing: 3px; 
            font-weight: 300;
            text-transform: uppercase;
        """
        )
        top_layout.addWidget(lbl_sub)

        layout.addLayout(top_layout)
        layout.addStretch()

        # Bottom Section (Progress & Status)
        bottom_layout = QVBoxLayout()
        bottom_layout.setContentsMargins(60, 20, 60, 40)

        # Status Text
        self.lbl_status = QLabel("Initializing system...")
        self.lbl_status.setStyleSheet(
            "color: #78909c; font-size: 13px; font-family: 'Segoe UI';"
        )
        self.lbl_status.setAlignment(Qt.AlignLeft)
        bottom_layout.addWidget(self.lbl_status)

        # Progress Bar Container
        progress_container = QFrame()
        progress_container.setFixedHeight(6)
        progress_container.setStyleSheet(
            "background-color: #263238; border-radius: 3px;"
        )
        progress_layout = QVBoxLayout(progress_container)
        progress_layout.setContentsMargins(0, 0, 0, 0)

        self.progress = QProgressBar()
        self.progress.setFixedHeight(6)
        self.progress.setTextVisible(False)
        self.progress.setStyleSheet(
            """
            QProgressBar {
                background-color: transparent;
                border-radius: 3px;
            }
            QProgressBar::chunk {
                background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 #00d2ff, stop:1 #3a7bd5);
                border-radius: 3px;
            }
        """
        )
        progress_layout.addWidget(self.progress)
        bottom_layout.addWidget(progress_container)

        # Copyright / Version
        version_layout = QHBoxLayout()
        lbl_copy = QLabel("© 2023 Zoom Studio")
        lbl_copy.setStyleSheet("color: #546e7a; font-size: 11px;")
        lbl_ver = QLabel("v2.5.0")
        lbl_ver.setStyleSheet("color: #546e7a; font-size: 11px; font-weight: bold;")

        version_layout.addWidget(lbl_copy)
        version_layout.addStretch()
        version_layout.addWidget(lbl_ver)
        bottom_layout.addLayout(version_layout)

        layout.addLayout(bottom_layout)

        # Timer
        self.counter = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_progress)
        self.timer.start(30)

    def update_progress(self):
        self.counter += 1
        self.progress.setValue(self.counter)

        if self.counter == 15:
            self.lbl_status.setText("Loading configuration...")
        elif self.counter == 35:
            self.lbl_status.setText("Establishing secure connection...")
        elif self.counter == 55:
            self.lbl_status.setText("Loading user preferences...")
        elif self.counter == 75:
            self.lbl_status.setText("Preparing workspace...")
        elif self.counter == 95:
            self.lbl_status.setText("Launching...")

        if self.counter >= 100:
            self.timer.stop()
            self.finished.emit()
            self.close()
