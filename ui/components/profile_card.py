from PyQt5.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QWidget
from PyQt5.QtCore import Qt, pyqtSignal, QSize
from PyQt5.QtGui import QColor
import qtawesome as qta
from ..styles import COLORS, FONT_FAMILY

class ProfileCard(QFrame):
    logout_requested = pyqtSignal()
    notifications_requested = pyqtSignal()
    clicked = pyqtSignal()

    def __init__(self, display_name="Admin", role="Admin", avatar_path=None, parent=None):
        super().__init__(parent)
        self.display_name = display_name
        self.role = role
        self.avatar_path = avatar_path
        self.is_collapsed = False
        self.isSelectable = False
        
        self.setFixedHeight(70)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: transparent;
                border-top: 1px solid {COLORS['border']};
            }}
        """)
        
        self.init_ui()

    def init_ui(self):
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(10, 5, 10, 5)
        self.layout.setSpacing(10)

        # Avatar
        self.lbl_avatar = QLabel()
        self.lbl_avatar.setFixedSize(40, 40)
        self.update_avatar(self.avatar_path)
        self.layout.addWidget(self.lbl_avatar)

        # Info Container (Hidden when collapsed)
        self.info_container = QWidget()
        self.info_layout = QVBoxLayout(self.info_container)
        self.info_layout.setContentsMargins(0, 0, 0, 0)
        self.info_layout.setSpacing(2)
        self.info_layout.setAlignment(Qt.AlignVCenter)

        self.lbl_name = QLabel(self.display_name)
        self.lbl_name.setStyleSheet(f"font-family: '{FONT_FAMILY}'; font-weight: bold; color: {COLORS['text']}; font-size: 14px;")
        self.info_layout.addWidget(self.lbl_name)

        self.lbl_role = QLabel(self.role)
        self.lbl_role.setStyleSheet(f"font-family: '{FONT_FAMILY}'; color: {COLORS['text_light']}; font-size: 12px;")
        self.info_layout.addWidget(self.lbl_role)

        self.layout.addWidget(self.info_container)
        self.layout.addStretch()

        # Actions (Hidden when collapsed)
        self.actions_container = QWidget()
        self.actions_layout = QHBoxLayout(self.actions_container)
        self.actions_layout.setContentsMargins(0, 0, 0, 0)
        self.actions_layout.setSpacing(5)

        # Notif
        self.btn_notif = QPushButton()
        self.btn_notif.setIcon(qta.icon("fa5s.bell", color=COLORS["text_light"]))
        self.btn_notif.setFlat(True)
        self.btn_notif.setFixedSize(30, 30)
        self.btn_notif.setCursor(Qt.PointingHandCursor)
        self.btn_notif.clicked.connect(self.notifications_requested.emit)
        self.actions_layout.addWidget(self.btn_notif)

        # Logout
        self.btn_logout = QPushButton()
        self.btn_logout.setIcon(qta.icon("fa5s.sign-out-alt", color=COLORS["danger"]))
        self.btn_logout.setFlat(True)
        self.btn_logout.setFixedSize(30, 30)
        self.btn_logout.setCursor(Qt.PointingHandCursor)
        self.btn_logout.clicked.connect(self.logout_requested.emit)
        self.actions_layout.addWidget(self.btn_logout)

        self.layout.addWidget(self.actions_container)

    def update_avatar(self, path):
        from ..helpers import apply_circular_avatar
        apply_circular_avatar(self.lbl_avatar, path, 40, COLORS['primary'], 2)

    def set_collapsed(self, collapsed):
        self.is_collapsed = collapsed
        self.info_container.setVisible(not collapsed)
        self.actions_container.setVisible(not collapsed)
        
        if collapsed:
            self.layout.setContentsMargins(5, 5, 5, 5)
        else:
            self.layout.setContentsMargins(10, 5, 10, 5)

    def setCompacted(self, compacted):
        """Alias for set_collapsed to satisfy FluentWindow interface."""
        self.set_collapsed(compacted)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)

    def setSelected(self, selected: bool):
        """
        Required by NavigationInterface.
        We don't need to do anything visual here as the card handles its own state,
        but the method must exist to prevent crashes.
        """
        pass
