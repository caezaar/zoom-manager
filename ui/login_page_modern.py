from PyQt5.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QFrame,
    QGraphicsDropShadowEffect,
    QMessageBox,
)
from PyQt5.QtCore import Qt, QPropertyAnimation, QPoint
from PyQt5.QtGui import QColor
import qtawesome as qta
from database.repositories import AuthRepository
from services.auth_service import AuthService


class ModernLoginPage(QDialog):
    def __init__(self):
        super().__init__()

        # Database Setup
        from database.database import get_db

        self.db_gen = get_db()
        self.db_session = next(self.db_gen)
        self.auth_repo = AuthRepository(self.db_session)
        self.auth_service = AuthService(self.auth_repo)
        self.user_data = None

        # Window Settings
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(900, 600)

        self.init_ui()

    def init_ui(self):
        # Main Container (Rounded Corners)
        self.container = QFrame(self)
        self.container.setGeometry(10, 10, 880, 580)
        self.container.setStyleSheet(
            """
            QFrame#Container {
                background-color: white;
                border-radius: 15px;
            }
        """
        )
        self.container.setObjectName("Container")

        # Shadow Effect
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(0)
        shadow.setColor(QColor(0, 0, 0, 60))
        self.container.setGraphicsEffect(shadow)

        # Layout
        main_layout = QHBoxLayout(self.container)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # --- Left Side (Branding) ---
        self.left_panel = QFrame()
        self.left_panel.setStyleSheet(
            """
            QFrame {
                background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:1, stop:0 #2c3e50, stop:1 #4ca1af);
                border-top-left-radius: 15px;
                border-bottom-left-radius: 15px;
            }
        """
        )
        left_layout = QVBoxLayout(self.left_panel)
        left_layout.setContentsMargins(40, 40, 40, 40)

        lbl_logo_icon = QLabel()
        lbl_logo_icon.setPixmap(
            qta.icon("fa5s.camera-retro", color="white").pixmap(100, 100)
        )
        lbl_logo_icon.setAlignment(Qt.AlignCenter)

        lbl_brand = QLabel("Z-Manager")
        lbl_brand.setAlignment(Qt.AlignCenter)
        lbl_brand.setStyleSheet(
            "color: white; font-size: 32px; font-weight: bold; font-family: 'Segoe UI'; margin-top: 10px;"
        )

        lbl_slogan = QLabel("نظام إدارة الاستديو الاحترافي")
        lbl_slogan.setAlignment(Qt.AlignCenter)
        lbl_slogan.setStyleSheet("color: #ecf0f1; font-size: 16px; margin-top: 5px;")

        left_layout.addStretch()
        left_layout.addWidget(lbl_logo_icon)
        left_layout.addWidget(lbl_brand)
        left_layout.addWidget(lbl_slogan)
        left_layout.addStretch()

        # --- Right Side (Login Form) ---
        self.right_panel = QFrame()
        self.right_panel.setStyleSheet(
            """
            QFrame {
                background-color: white;
                border-top-right-radius: 15px;
                border-bottom-right-radius: 15px;
            }
        """
        )
        right_layout = QVBoxLayout(self.right_panel)
        right_layout.setContentsMargins(50, 50, 50, 50)
        right_layout.setSpacing(20)

        # Close Button
        btn_close = QPushButton("×")
        btn_close.setFixedSize(30, 30)
        btn_close.setCursor(Qt.PointingHandCursor)
        btn_close.clicked.connect(self.close)
        btn_close.setStyleSheet(
            """
            QPushButton {
                border: none;
                font-size: 20px;
                color: #999;
                background: transparent;
            }
            QPushButton:hover { color: red; }
        """
        )

        header_layout = QHBoxLayout()
        header_layout.addStretch()
        header_layout.addWidget(btn_close)

        # Form Title
        lbl_welcome = QLabel("مرحباً بك مجدداً! 👋")
        lbl_welcome.setStyleSheet("font-size: 24px; font-weight: bold; color: #333;")
        lbl_welcome.setAlignment(Qt.AlignCenter)

        lbl_instruction = QLabel("يرجى تسجيل الدخول للمتابعة")
        lbl_instruction.setStyleSheet("font-size: 14px; color: #777;")
        lbl_instruction.setAlignment(Qt.AlignCenter)

        # Inputs
        self.inp_user = QLineEdit()
        self.inp_user.setPlaceholderText("اسم المستخدم")
        self.inp_user.setFixedHeight(45)
        self.inp_user.setStyleSheet(self.get_input_style())

        self.inp_pass = QLineEdit()
        self.inp_pass.setPlaceholderText("كلمة المرور")
        self.inp_pass.setEchoMode(QLineEdit.Password)
        self.inp_pass.setFixedHeight(45)
        self.inp_pass.setStyleSheet(self.get_input_style())
        self.inp_pass.returnPressed.connect(self.check_login)

        # Login Button
        btn_login = QPushButton("تسجيل الدخول")
        btn_login.setFixedHeight(50)
        btn_login.setCursor(Qt.PointingHandCursor)
        btn_login.clicked.connect(self.check_login)
        btn_login.setStyleSheet(
            """
            QPushButton {
                background-color: #2c3e50;
                color: white;
                font-size: 16px;
                font-weight: bold;
                border-radius: 25px;
            }
            QPushButton:hover {
                background-color: #34495e;
            }
            QPushButton:pressed {
                background-color: #1abc9c;
            }
        """
        )

        # Footer
        lbl_footer = QLabel("Zoom Studio Manager v1.0")
        lbl_footer.setAlignment(Qt.AlignCenter)
        lbl_footer.setStyleSheet("color: #ccc; font-size: 12px;")

        # Assemble Right Layout
        right_layout.addLayout(header_layout)
        right_layout.addStretch()
        right_layout.addWidget(lbl_welcome)
        right_layout.addWidget(lbl_instruction)
        right_layout.addSpacing(30)
        right_layout.addWidget(self.inp_user)
        right_layout.addWidget(self.inp_pass)
        right_layout.addSpacing(20)
        right_layout.addWidget(btn_login)
        right_layout.addStretch()
        right_layout.addWidget(lbl_footer)

        # Add Panels to Main Layout
        main_layout.addWidget(self.left_panel, 40)  # 40% width
        main_layout.addWidget(self.right_panel, 60)  # 60% width

    def get_input_style(self):
        return """
            QLineEdit {
                border: 2px solid #eee;
                border-radius: 10px;
                padding: 0 15px;
                font-size: 14px;
                background-color: #f9f9f9;
            }
            QLineEdit:focus {
                border: 2px solid #2c3e50;
                background-color: white;
            }
        """

    def check_login(self):
        username = self.inp_user.text().strip()
        password = self.inp_pass.text().strip()

        success, result = self.auth_service.login(username, password)

        if success:
            user = result
            self.user_data = (
                user.id,
                user.username,
                user.permissions,
                user.profile_picture,
            )
            self.accept()
        else:
            self.shake_window()
            QMessageBox.warning(self, "خطأ", result)

    def shake_window(self):
        anim = QPropertyAnimation(self.container, b"pos")
        anim.setDuration(300)
        anim.setLoopCount(3)
        anim.setStartValue(QPoint(10, 10))
        anim.setKeyValueAt(0.2, QPoint(5, 10))
        anim.setKeyValueAt(0.4, QPoint(15, 10))
        anim.setEndValue(QPoint(10, 10))
        anim.start()

    # Enable dragging the frameless window
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.old_pos = event.globalPos()

    def mouseMoveEvent(self, event):
        if hasattr(self, "old_pos"):
            delta = QPoint(event.globalPos() - self.old_pos)
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.old_pos = event.globalPos()
