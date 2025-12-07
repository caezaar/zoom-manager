from PyQt5.QtWidgets import QFrame, QHBoxLayout, QPushButton, QLabel
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
import qtawesome as qta


class TitleBar(QFrame):
    def __init__(
        self, parent=None, title="Z-Manager", display_name="Admin", avatar_path=None
    ):
        super().__init__(parent)
        self.parent_window = parent
        self.avatar_path = avatar_path
        self.setFixedHeight(50)
        self.setStyleSheet(
            """
            QFrame {
                background-color: white;
                border-top-left-radius: 10px;
                border-top-right-radius: 10px;
                border-bottom: 1px solid #e0e0e0;
            }
        """
        )
        self.init_ui(title, display_name)

    def init_ui(self, title, display_name):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 0, 15, 0)

        # Sidebar Toggle
        btn_menu = QPushButton()
        btn_menu.setIcon(qta.icon("fa5s.bars", color="#555"))
        btn_menu.setFlat(True)
        btn_menu.setCursor(Qt.PointingHandCursor)
        if hasattr(self.parent_window, "sidebar"):
            btn_menu.clicked.connect(self.parent_window.sidebar.toggle_sidebar)
        layout.addWidget(btn_menu)

        # Logo & Title
        lbl_logo = QLabel(title)
        lbl_logo.setFont(QFont("Segoe UI", 12, QFont.Bold))
        lbl_logo.setStyleSheet("color: #333;")
        layout.addWidget(lbl_logo)

        layout.addStretch()

        # Window Controls
        btn_min = QPushButton()
        btn_min.setIcon(qta.icon("fa5s.minus", color="#555"))
        btn_min.setFixedSize(35, 35)
        btn_min.clicked.connect(self.parent_window.showMinimized)
        btn_min.setCursor(Qt.PointingHandCursor)
        btn_min.setStyleSheet(
            """
            QPushButton { border: none; background: transparent; border-radius: 5px; }
            QPushButton:hover { background-color: #e0e0e0; }
        """
        )

        self.btn_max = QPushButton()
        self.btn_max.setIcon(qta.icon("fa5s.window-maximize", color="#555"))
        self.btn_max.setFixedSize(35, 35)
        self.btn_max.clicked.connect(self.parent_window.maximize_restore)
        self.btn_max.setCursor(Qt.PointingHandCursor)
        self.btn_max.setStyleSheet(
            """
            QPushButton { border: none; background: transparent; border-radius: 5px; }
            QPushButton:hover { background-color: #e0e0e0; }
        """
        )

        btn_close = QPushButton()
        btn_close.setIcon(qta.icon("fa5s.times", color="#555"))
        btn_close.setFixedSize(35, 35)
        btn_close.clicked.connect(self.parent_window.confirm_exit)
        btn_close.setCursor(Qt.PointingHandCursor)
        btn_close.setStyleSheet(
            """
            QPushButton { border: none; background: transparent; border-radius: 5px; }
            QPushButton:hover { background-color: #ff4d4d; }
            QPushButton:hover { icon-size: 16px; } 
        """
        )

        layout.addWidget(btn_min)
        layout.addWidget(self.btn_max)
        layout.addWidget(btn_close)

    def update_max_icon(self, is_maximized):
        if is_maximized:
            self.btn_max.setIcon(qta.icon("fa5s.window-restore", color="#555"))
        else:
            self.btn_max.setIcon(qta.icon("fa5s.window-maximize", color="#555"))
