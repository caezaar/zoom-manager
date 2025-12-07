from PyQt5.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QGraphicsDropShadowEffect,
    QDoubleSpinBox,
    QAbstractSpinBox,
    QLineEdit,
    QWidget,
)
from PyQt5.QtCore import Qt, QPoint
from PyQt5.QtGui import QMouseEvent
import qtawesome as qta
from ..styles import COLORS


class ModernDialog(QDialog):
    def __init__(self, title, parent=None, width=450, height=600):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.resize(width, height)
        self.setLayoutDirection(Qt.RightToLeft)

        # Window Management State
        self._grip_size = 10
        self._dragging = False
        self._drag_pos = QPoint()
        self._resizing = False
        self._resize_edge = None
        self._is_maximized = False
        self._normal_geometry = None

        self.setMouseTracking(True)

        self.init_base_ui(title)

    def init_base_ui(self, title_text):
        # Main Container
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(10, 10, 10, 10)

        self.container = QFrame()
        self.container.setObjectName("DialogContainer")
        self.container.setStyleSheet(
            f"""
            QFrame#DialogContainer {{
                background-color: white;
                border-radius: 15px;
                border: 1px solid {COLORS['border']};
            }}
            QLabel {{ font-family: 'Segoe UI', sans-serif; color: {COLORS['text']}; }}
        """
        )

        # Shadow
        self.shadow = QGraphicsDropShadowEffect()
        self.shadow.setBlurRadius(20)
        self.shadow.setXOffset(0)
        self.shadow.setYOffset(5)
        self.shadow.setColor(Qt.gray)
        self.container.setGraphicsEffect(self.shadow)
        self.main_layout.addWidget(self.container)

        # Inner Layout
        self.inner_layout = QVBoxLayout(self.container)
        self.inner_layout.setContentsMargins(0, 0, 0, 0)
        self.inner_layout.setSpacing(0)

        # Header
        self.header = QFrame()
        self.header.setFixedHeight(50)
        self.header.setStyleSheet(
            f"background-color: {COLORS['primary']}; border-top-left-radius: 15px; border-top-right-radius: 15px;"
        )
        h_layout = QHBoxLayout(self.header)
        h_layout.setContentsMargins(15, 0, 15, 0)

        title = QLabel(title_text)
        title.setStyleSheet("color: white; font-size: 16px; font-weight: bold;")

        # Window Controls
        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(5)

        # Maximize/Restore Button
        self.btn_maximize = QPushButton()
        self.btn_maximize.setIcon(qta.icon("fa5s.expand", color="white"))
        self.btn_maximize.setFlat(True)
        self.btn_maximize.setCursor(Qt.PointingHandCursor)
        self.btn_maximize.setFixedSize(30, 30)
        self.btn_maximize.clicked.connect(self.toggle_maximize)
        self.btn_maximize.setAutoDefault(False)
        self.btn_maximize.setDefault(False)

        btn_close = QPushButton()
        btn_close.setIcon(qta.icon("fa5s.times", color="white"))
        btn_close.setFlat(True)
        btn_close.setCursor(Qt.PointingHandCursor)
        btn_close.setFixedSize(30, 30)
        btn_close.clicked.connect(self.reject)
        btn_close.setAutoDefault(False)
        btn_close.setDefault(False)

        controls_layout.addWidget(self.btn_maximize)
        controls_layout.addWidget(btn_close)

        h_layout.addWidget(title)
        h_layout.addStretch()
        h_layout.addLayout(controls_layout)
        self.inner_layout.addWidget(self.header)

        # Body Container
        self.body = QWidget()
        self.body_layout = QVBoxLayout(self.body)
        self.body_layout.setContentsMargins(25, 25, 25, 25)
        self.body_layout.setSpacing(15)
        self.inner_layout.addWidget(self.body)

        # Footer Container
        self.footer = QWidget()
        self.footer_layout = QHBoxLayout(self.footer)
        self.footer_layout.setContentsMargins(25, 0, 25, 25)
        self.inner_layout.addWidget(self.footer)

    # --- Window Management Methods ---

    def toggle_maximize(self):
        if self._is_maximized:
            self.showNormal()
            self._is_maximized = False
            self.btn_maximize.setIcon(qta.icon("fa5s.expand", color="white"))

            # Restore Normal Style
            self.container.setStyleSheet(
                f"""
                QFrame#DialogContainer {{
                    background-color: white;
                    border-radius: 15px;
                    border: 1px solid {COLORS['border']};
                }}
                QLabel {{ font-family: 'Segoe UI', sans-serif; color: {COLORS['text']}; }}
            """
            )
            self.header.setStyleSheet(
                f"background-color: {COLORS['primary']}; border-top-left-radius: 15px; border-top-right-radius: 15px;"
            )
            self.main_layout.setContentsMargins(10, 10, 10, 10)

            # Recreate shadow effect as the previous one is deleted when removed
            self.shadow = QGraphicsDropShadowEffect()
            self.shadow.setBlurRadius(20)
            self.shadow.setXOffset(0)
            self.shadow.setYOffset(5)
            self.shadow.setColor(Qt.gray)
            self.container.setGraphicsEffect(self.shadow)
        else:
            self._normal_geometry = self.geometry()
            self.showMaximized()
            self._is_maximized = True
            self.btn_maximize.setIcon(qta.icon("fa5s.compress", color="white"))

            # Apply Maximized Style (Square corners, no borders)
            self.container.setStyleSheet(
                f"""
                QFrame#DialogContainer {{
                    background-color: white;
                    border-radius: 0px;
                    border: none;
                }}
                QLabel {{ font-family: 'Segoe UI', sans-serif; color: {COLORS['text']}; }}
            """
            )
            self.header.setStyleSheet(
                f"background-color: {COLORS['primary']}; border-radius: 0px;"
            )
            self.main_layout.setContentsMargins(0, 0, 0, 0)
            self.container.setGraphicsEffect(None)  # Remove shadow in maximized

    def mousePressEvent(self, event: QMouseEvent):
        if self._is_maximized:
            super().mousePressEvent(event)
            return

        if event.button() == Qt.LeftButton:
            # Check resize
            edge = self._get_resize_edge(event.pos())
            if edge:
                self._resizing = True
                self._resize_edge = edge
                self._drag_pos = event.globalPos()
            else:
                # Check drag (only on header)
                # Map header pos to global to check if click is inside header rect
                header_rect = self.header.rect()
                # We need to translate click pos to header coord space or check if click is in header area relative to window
                # Header is at top, height 50 + margins
                # Simple check: if y < 60 (approx header height + margin)
                if event.pos().y() < 70:  # 10 margin + 50 header + buffer
                    self._dragging = True
                    self._drag_pos = event.globalPos() - self.frameGeometry().topLeft()

        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent):
        if self._is_maximized:
            super().mouseMoveEvent(event)
            return

        # Update Cursor Shape
        edge = self._get_resize_edge(event.pos())
        if edge:
            if edge in ["left", "right"]:
                self.setCursor(Qt.SizeHorCursor)
            elif edge in ["top", "bottom"]:
                self.setCursor(Qt.SizeVerCursor)
            elif edge in ["top_left", "bottom_right"]:
                self.setCursor(Qt.SizeFDiagCursor)
            elif edge in ["top_right", "bottom_left"]:
                self.setCursor(Qt.SizeBDiagCursor)
        else:
            self.setCursor(Qt.ArrowCursor)

        if self._resizing:
            delta = event.globalPos() - self._drag_pos
            self._drag_pos = event.globalPos()
            self._resize_window(delta)
        elif self._dragging:
            self.move(event.globalPos() - self._drag_pos)

        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent):
        self._dragging = False
        self._resizing = False
        self._resize_edge = None
        self.setCursor(Qt.ArrowCursor)
        super().mouseReleaseEvent(event)

    def _get_resize_edge(self, pos):
        r = self.rect()
        x, y, w, h = pos.x(), pos.y(), r.width(), r.height()
        m = self._grip_size

        on_left = x < m
        on_right = x > w - m
        on_top = y < m
        on_bottom = y > h - m

        if on_top and on_left:
            return "top_left"
        if on_top and on_right:
            return "top_right"
        if on_bottom and on_left:
            return "bottom_left"
        if on_bottom and on_right:
            return "bottom_right"
        if on_left:
            return "left"
        if on_right:
            return "right"
        if on_top:
            return "top"
        if on_bottom:
            return "bottom"
        return None

    def _resize_window(self, delta):
        geo = self.geometry()
        dx = delta.x()
        dy = delta.y()

        if "left" in self._resize_edge:
            geo.setLeft(geo.left() + dx)
        if "right" in self._resize_edge:
            geo.setRight(geo.right() + dx)
        if "top" in self._resize_edge:
            geo.setTop(geo.top() + dy)
        if "bottom" in self._resize_edge:
            geo.setBottom(geo.bottom() + dy)

        # Enforce minimum size
        if geo.width() < 300:
            return
        if geo.height() < 200:
            return

        self.setGeometry(geo)

    def add_footer_buttons(self, save_text="حفظ", save_callback=None):
        btn_save = QPushButton(f" {save_text} ")
        btn_save.setIcon(qta.icon("fa5s.save", color="white"))
        btn_save.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {COLORS['success']}; color: white; 
                border-radius: 8px; padding: 10px 20px; font-weight: bold; font-size: 14px;
            }}
            QPushButton:hover {{ opacity: 0.9; }}
        """
        )
        btn_save.setCursor(Qt.PointingHandCursor)
        btn_save.setAutoDefault(True)
        btn_save.setDefault(True)
        if save_callback:
            btn_save.clicked.connect(save_callback)

        btn_cancel = QPushButton(" إلغاء ")
        btn_cancel.setStyleSheet(
            """
            QPushButton {
                background-color: #f8f9fa; color: #333; border: 1px solid #ddd;
                border-radius: 8px; padding: 10px 20px; font-weight: bold; font-size: 14px;
            }
            QPushButton:hover { background-color: #e2e6ea; }
        """
        )
        btn_cancel.setCursor(Qt.PointingHandCursor)
        btn_cancel.clicked.connect(self.reject)

        self.footer_layout.addWidget(btn_save)
        self.footer_layout.addWidget(btn_cancel)

    def create_input(self, placeholder, icon_name, is_password=False, is_number=False):
        container = QFrame()
        container.setMinimumHeight(55)
        container.setStyleSheet(
            f"""
            QFrame {{
                border: 1px solid {COLORS['border']};
                border-radius: 8px;
                background-color: #f9f9f9;
            }}
            QFrame:hover {{ border: 1px solid {COLORS['primary']}; }}
        """
        )
        l = QHBoxLayout(container)
        l.setContentsMargins(10, 12, 10, 12)

        icon = QLabel()
        icon.setPixmap(qta.icon(icon_name, color=COLORS["text_light"]).pixmap(16, 16))
        l.addWidget(icon)

        if is_number:
            inp = QDoubleSpinBox()
            inp.setButtonSymbols(QAbstractSpinBox.NoButtons)  # Hide arrows
            inp.setFrame(False)
            inp.setStyleSheet("background: transparent; border: none; font-size: 14px;")
            inp.setMaximum(1000000)
        else:
            inp = QLineEdit()
            inp.setPlaceholderText(placeholder)
            inp.setStyleSheet("border: none; background: transparent; font-size: 14px;")
            if is_password:
                inp.setEchoMode(QLineEdit.Password)

        l.addWidget(inp, 1)
        return container, inp

    def create_action_button(self, text, icon_name):
        btn = QPushButton(f" {text}")
        btn.setIcon(qta.icon(icon_name, color=COLORS["text"]))
        btn.setStyleSheet(
            f"""
            QPushButton {{
                background-color: white;
                border: 1px solid {COLORS['border']};
                color: {COLORS['text']};
                border-radius: 8px;
                padding: 8px 15px;
                font-weight: bold;
                font-size: 13px;
            }}
            QPushButton:hover {{
                background-color: #f1f3f5;
                border-color: {COLORS['primary']};
                color: {COLORS['primary']};
            }}
            QPushButton:disabled {{
                background-color: #f8f9fa;
                color: #adb5bd;
                border-color: #e9ecef;
            }}
        """
        )
        btn.setCursor(Qt.PointingHandCursor)
        return btn
