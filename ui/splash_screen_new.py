import math
from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import (
    QColor,
    QFont,
    QPainter,
    QRadialGradient,
    QBrush,
    QPen,
    QPainterPath,
    QLinearGradient,
)


class ModernSplashScreen(QWidget):
    finished = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(800, 500)

        # Animation variables
        self.t = 0
        self.wave_phase = 0
        self.progress_value = 0

        # Background Orbs (Darker for contrast)
        self.orbs = [
            {
                "x": 0.2,
                "y": 0.2,
                "r": 400,
                "color": QColor(0, 150, 200, 100),
                "speed": 0.02,
            },
            {
                "x": 0.8,
                "y": 0.8,
                "r": 450,
                "color": QColor(40, 80, 180, 100),
                "speed": 0.015,
            },
            {
                "x": 0.8,
                "y": 0.2,
                "r": 350,
                "color": QColor(100, 40, 140, 80),
                "speed": 0.025,
            },
            {
                "x": 0.2,
                "y": 0.8,
                "r": 400,
                "color": QColor(0, 120, 100, 80),
                "speed": 0.01,
            },
        ]

        # Layout for Status Text only
        layout = QVBoxLayout(self)
        layout.setContentsMargins(50, 350, 50, 50)  # Push content down

        self.lbl_status = QLabel("جاري بدء النظام...")
        self.lbl_status.setAlignment(Qt.AlignCenter)
        self.lbl_status.setStyleSheet(
            """
            color: rgba(255, 255, 255, 0.6); 
            font-size: 14px; 
            font-family: 'Segoe UI', 'Arial', sans-serif;
            letter-spacing: 1px;
        """
        )
        layout.addWidget(self.lbl_status)

        # Timers
        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self.update_animation)
        self.anim_timer.start(16)  # ~60 FPS

        self.progress_timer = QTimer(self)
        self.progress_timer.timeout.connect(self.update_progress)
        self.progress_timer.start(30)

    def paintEvent(self, event):
        if not self.isVisible():
            return

        painter = QPainter(self)
        try:
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setRenderHint(QPainter.TextAntialiasing)

            width = self.width()
            height = self.height()

            # 1. Draw Dark Premium Background
            painter.fillRect(self.rect(), QColor(15, 18, 25))

            # 2. Draw Subtle Mesh Gradient
            for orb in self.orbs:
                ox = orb["x"] * width + math.sin(self.t * orb["speed"]) * 50
                oy = orb["y"] * height + math.cos(self.t * orb["speed"] * 1.5) * 50
                radial = QRadialGradient(ox, oy, orb["r"])
                radial.setColorAt(0, orb["color"])
                radial.setColorAt(1, QColor(0, 0, 0, 0))
                painter.setBrush(QBrush(radial))
                painter.setPen(Qt.NoPen)
                painter.drawRect(self.rect())

            # 3. Draw "Liquid Text"
            # Create Text Path
            font = QFont("Segoe UI", 80, QFont.Black)
            font.setStyleStrategy(QFont.PreferAntialias)

            # Center the text
            text = "ستديو زووم"
            # fm = QFont(font) # Unused
            
            path = QPainterPath()
            # Approximate centering:
            path.addText(180, 280, font, text)

            # A. Draw Empty Text (Outline/Glass)
            pen = QPen(QColor(255, 255, 255, 30))
            pen.setWidth(2)
            painter.setPen(pen)
            painter.setBrush(Qt.NoBrush)
            painter.drawPath(path)

            # B. Draw Liquid Fill
            painter.save()
            painter.setClipPath(path)  # Clip drawing to text shape

            # Calculate Liquid Height
            fill_height = height - (self.progress_value / 100.0 * height)

            # Create Wave Path
            wave_path = QPainterPath()
            wave_path.moveTo(0, height)
            wave_path.lineTo(0, fill_height)

            # Draw Sine Wave
            for x in range(0, width, 5):
                y = 10 * math.sin(0.02 * x + self.wave_phase) + fill_height
                wave_path.lineTo(x, y)

            wave_path.lineTo(width, height)
            wave_path.closeSubpath()

            # Fill with Gradient
            gradient = QLinearGradient(0, fill_height - 50, 0, height)
            gradient.setColorAt(0, QColor(0, 210, 255))  # Cyan Top
            gradient.setColorAt(1, QColor(0, 100, 200))  # Blue Bottom

            painter.setBrush(QBrush(gradient))
            painter.setPen(Qt.NoPen)
            painter.drawPath(wave_path)

            painter.restore()  # Remove clip

            # 4. Draw Border
            pen = QPen(QColor(255, 255, 255, 20))
            pen.setWidth(1)
            painter.setPen(pen)
            painter.setBrush(Qt.NoBrush)
            painter.drawRoundedRect(1, 1, width - 2, height - 2, 15, 15)
        finally:
            painter.end()

    def update_animation(self):
        if not self.isVisible():
            return
        self.t += 1
        self.wave_phase += 0.1  # Move wave
        self.update()

    def update_progress(self):
        self.progress_value += 0.5  # Slower progress for effect

        # Arabic Status Updates
        if self.progress_value < 20:
            self.lbl_status.setText("جاري تحميل الإعدادات...")
        elif self.progress_value < 40:
            self.lbl_status.setText("التحقق من الاتصال...")
        elif self.progress_value < 60:
            self.lbl_status.setText("تجهيز واجهة المستخدم...")
        elif self.progress_value < 80:
            self.lbl_status.setText("تحميل بيانات الاستوديو...")
        elif self.progress_value < 95:
            self.lbl_status.setText("جاري الفتح...")

        if self.progress_value >= 100:
            self.stop_timers()
            self.finished.emit()
            self.close()

    def stop_timers(self):
        if self.anim_timer.isActive():
            self.anim_timer.stop()
        if self.progress_timer.isActive():
            self.progress_timer.stop()

    def closeEvent(self, event):
        self.stop_timers()
        super().closeEvent(event)
