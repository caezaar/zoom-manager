from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QPushButton,
    QFrame,
    QLabel,
    QHBoxLayout,
)
from PyQt5.QtCore import (
    Qt,
    pyqtSignal,
    QSize,
    QPropertyAnimation,
    QEasingCurve,
    QParallelAnimationGroup,
)
from PyQt5.QtGui import QColor
import qtawesome as qta
from .styles import COLORS
from services.auth_service import AuthService


class Sidebar(QFrame):
    page_changed = pyqtSignal(int)
    logout_requested = pyqtSignal()

    def __init__(self, user_perms="", user_data=None):
        super().__init__()
        # Initialize AuthService (Ideally passed in, but for now we init here)
        # We need a repo for AuthService, but has_permission is static-like logic currently.
        # However, to follow pattern, let's just use the logic directly or create service.
        # Since we don't have the repo instance passed to Sidebar easily without changing Main,
        # and has_permission doesn't need DB, we can use a lightweight service or static method.
        # For now, let's instantiate a dummy service or just use the logic if it was static.
        # But wait, we defined it as instance method.
        # Let's just use the logic here for now to save complexity of passing repo,
        # OR better: make has_permission static in AuthService since it just checks string.

        self.perms_list = user_perms
        self.user_data = user_data
        self.auth_service = AuthService(None)  # No repo needed for has_permission

        self.full_width = 220
        self.collapsed_width = 65
        self.is_collapsed = False
        self.auto_minimize = False

        self.setObjectName("Sidebar")
        self.setFixedWidth(self.full_width)
        self.setLayoutDirection(Qt.RightToLeft)

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(5, 20, 5, 0)
        self.layout.setSpacing(5)

        # --- Header (Main Menu) ---
        self.header_container = QWidget()
        self.header_layout = QHBoxLayout(self.header_container)
        self.header_layout.setContentsMargins(10, 10, 10, 10)

        self.title_lbl = QLabel("القائمة الرئيسية")
        self.title_lbl.setObjectName("SidebarTitle")
        self.header_layout.addWidget(self.title_lbl)

        self.header_layout.addStretch()
        self.layout.addWidget(self.header_container)

        # Separator
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet(f"color: {COLORS['border']}; margin-bottom: 10px;")
        self.layout.addWidget(line)

        self.buttons_config = [
            ("نظرة عامة", "fa5s.chart-pie", 0, "home"),
            ("حجز جديد", "fa5s.plus", 1, "new_booking"),
            ("الحجوزات", "fa5s.calendar-check", 7, "bookings"),
            ("المعاملات", "fa5s.file-invoice-dollar", 2, "orders"),
            ("الأرشيف", "fa5s.archive", 8, "archive"),
            ("المراجعة", "fa5s.tasks", 6, "review"),
            ("الموظفين", "fa5s.user-tie", 3, "employees"),
            ("المالية", "fa5s.wallet", 4, "finance"),
            ("الإعدادات", "fa5s.cog", 5, "settings"),
        ]

        self.btn_widgets = []

        for text, icon_name, index, perm_key in self.buttons_config:
            if self.auth_service.has_permission(self.perms_list, perm_key):
                btn = QPushButton()
                btn.setProperty("full_text", f" {text}")
                btn.setProperty("icon_name", icon_name)
                btn.setText(f" {text}")
                btn.setIcon(qta.icon(icon_name, color=COLORS["text"]))
                btn.setIconSize(QSize(18, 18))
                btn.setCheckable(True)
                btn.setAutoExclusive(True)
                btn.setFixedHeight(45)
                btn.setCursor(Qt.PointingHandCursor)
                btn.setLayoutDirection(Qt.RightToLeft)

                # Use Class for Styling
                btn.setProperty("class", "SidebarBtn")

                btn.clicked.connect(
                    lambda checked, idx=index: [
                        self.update_icons(),
                        self.page_changed.emit(idx),
                    ]
                )

                self.layout.addWidget(btn)
                self.btn_widgets.append((index, btn))

        if self.btn_widgets:
            self.btn_widgets[0][1].setChecked(True)
            self.update_icons()

        self.layout.addStretch()

        # --- Profile Section ---
        self.setup_profile_section()

    def setup_profile_section(self):
        self.profile_container = QFrame()
        self.profile_container.setObjectName("ProfileContainer")
        self.profile_container.setFixedHeight(85)
        self.profile_container.setCursor(Qt.PointingHandCursor)

        p_layout = QHBoxLayout(self.profile_container)
        p_layout.setContentsMargins(15, 10, 15, 15)
        p_layout.setSpacing(15)

        # Avatar
        self.lbl_avatar = QLabel()
        self.lbl_avatar.setFixedSize(48, 48)
        # Avatar style is dynamic (image), so keep inline or use ID
        self.lbl_avatar.setStyleSheet(
            f"border-radius: 24px; background-color: white; border: 2px solid {COLORS['border']};"
        )
        p_layout.addWidget(self.lbl_avatar)

        # Info
        info_container = QWidget()
        info_container.setStyleSheet("background: transparent; border: none;")
        info_layout = QVBoxLayout(info_container)
        info_layout.setContentsMargins(0, 0, 0, 0)
        info_layout.setSpacing(4)
        info_layout.setAlignment(Qt.AlignVCenter)

        self.lbl_name = QLabel()
        self.lbl_name.setObjectName("ProfileName")
        info_layout.addWidget(self.lbl_name)

        self.lbl_role = QLabel("Admin")
        self.lbl_role.setObjectName("ProfileRole")
        info_layout.addWidget(self.lbl_role)

        p_layout.addWidget(info_container)
        p_layout.addStretch()

        # Notification Icon
        self.btn_notif = QPushButton()
        self.btn_notif.setIcon(qta.icon("fa5s.bell", color=COLORS["text_light"]))
        self.btn_notif.setFlat(True)
        self.btn_notif.setFixedSize(30, 30)
        self.btn_notif.setCursor(Qt.PointingHandCursor)
        self.btn_notif.clicked.connect(self.show_notifications)
        self.btn_notif.setObjectName("ProfileIconBtn")
        p_layout.addWidget(self.btn_notif)

        # Logout Button
        self.btn_logout = QPushButton()
        self.btn_logout.setIcon(qta.icon("fa5s.sign-out-alt", color=COLORS["danger"]))
        self.btn_logout.setFlat(True)
        self.btn_logout.setFixedSize(30, 30)
        self.btn_logout.setCursor(Qt.PointingHandCursor)
        self.btn_logout.clicked.connect(self.request_logout)
        self.btn_logout.setObjectName("LogoutBtn")
        p_layout.addWidget(self.btn_logout)

        self.layout.addWidget(self.profile_container)

        if self.user_data:
            name = self.user_data[1]
            avatar = self.user_data[3] if len(self.user_data) > 3 else None
            role = "Admin" if "all" in self.perms_list else "User"
            self.update_profile(name, avatar, role)
        else:
            self.update_profile("Admin", None, "Super Admin")

    def show_notifications(self):
        from .notifications import NotificationManager
        from .dialogs.modern_dialog import ModernDialog
        from PyQt5.QtWidgets import QListWidget, QListWidgetItem

        history = NotificationManager().get_history()
        dialog = ModernDialog("الإشعارات", self, width=400, height=500)
        list_widget = QListWidget()
        list_widget.setStyleSheet("border: none; background: transparent;")

        if not history:
            item = QListWidgetItem("لا توجد إشعارات جديدة")
            item.setTextAlignment(Qt.AlignCenter)
            list_widget.addItem(item)
        else:
            for notif in history:
                msg = f"{notif['time']} - {notif['title']}\n{notif['message']}"
                item = QListWidgetItem(msg)
                if notif["type"] == "ERROR":
                    item.setForeground(QColor(COLORS["danger"]))
                elif notif["type"] == "SUCCESS":
                    item.setForeground(QColor(COLORS["success"]))
                list_widget.addItem(item)

        dialog.body_layout.addWidget(list_widget)
        dialog.exec_()

    def update_profile(self, name, avatar_path, role=None):
        self.lbl_name.setText(name)
        if role:
            self.lbl_role.setText(role)

        from .helpers import apply_circular_avatar
        
        # Determine border color based on theme or role if needed, default to primary
        apply_circular_avatar(self.lbl_avatar, avatar_path, 48, COLORS['primary'], 2)

    def update_icons(self):
        for _, btn in self.btn_widgets:
            icon_name = btn.property("icon_name")
            if btn.isChecked():
                btn.setIcon(qta.icon(icon_name, color="white"))
            else:
                btn.setIcon(qta.icon(icon_name, color=COLORS["text"]))

    def toggle_sidebar(self):
        self.is_collapsed = not self.is_collapsed

        self.anim = QPropertyAnimation(self, b"minimumWidth")
        self.anim.setDuration(300)
        self.anim.setEasingCurve(QEasingCurve.InOutQuart)

        self.anim_max = QPropertyAnimation(self, b"maximumWidth")
        self.anim_max.setDuration(300)
        self.anim_max.setEasingCurve(QEasingCurve.InOutQuart)

        self.group = QParallelAnimationGroup()
        self.group.addAnimation(self.anim)
        self.group.addAnimation(self.anim_max)

        if self.is_collapsed:
            self.anim.setStartValue(self.full_width)
            self.anim.setEndValue(self.collapsed_width)
            self.anim_max.setStartValue(self.full_width)
            self.anim_max.setEndValue(self.collapsed_width)
            self.title_lbl.hide()
            self.profile_container.setVisible(False)
        else:
            self.anim.setStartValue(self.collapsed_width)
            self.anim.setEndValue(self.full_width)
            self.anim_max.setStartValue(self.collapsed_width)
            self.anim_max.setEndValue(self.full_width)
            self.title_lbl.show()
            self.profile_container.setVisible(True)

        self.group.start()

        for _, btn in self.btn_widgets:
            # Force style update
            if self.is_collapsed:
                btn.setText("")
                btn.setToolTip(btn.property("full_text").strip())
                btn.setProperty("class", "SidebarBtnCollapsed")
            else:
                btn.setText(btn.property("full_text"))
                btn.setToolTip("")
                btn.setProperty("class", "SidebarBtn")

            # Re-polish to apply new class style
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def handle_click(self, page_name):
        name_map = {
            "home": 0,
            "new_booking": 1,
            "orders": 2,
            "employees": 3,
            "finance": 4,
            "settings": 5,
            "review": 6,
            "bookings": 7,
            "archive": 8,
        }
        idx = name_map.get(page_name)
        if idx is not None:
            for i, btn in self.btn_widgets:
                if i == idx:
                    btn.setChecked(True)
                    self.update_icons()
                    self.page_changed.emit(idx)
                    if (
                        page_name == "settings"
                        and self.auto_minimize
                        and not self.is_collapsed
                    ):
                        self.toggle_sidebar()
                    break

    def request_logout(self):
        self.logout_requested.emit()
