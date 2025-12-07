from PyQt5.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QListWidget,
    QStackedWidget,
    QListWidgetItem,
    QVBoxLayout,
    QLabel,
)
from PyQt5.QtCore import Qt, QSize
import qtawesome as qta

from services.storage import StorageService
from utils.backup_manager import BackupManager
from ui.styles import COLORS
from ui.pages.settings import (
    GeneralTab,
    PrintersTab,
    ServicesTab,
    CategoriesTab,
    UsersTab,
    LogsTab,
    SystemTab,
    ProfileTab,
    ShortcutsTab,
    DashboardTab,
)


class SettingsPage(QWidget):
    def __init__(
        self,
        settings_service,
        auth_service,
        booking_service,
        gift_service,
        main_app_callback,
        user_perms,
    ):
        super().__init__()
        self.settings_service = settings_service
        self.auth_service = auth_service
        self.booking_service = booking_service
        self.gift_service = gift_service
        self.main_app_callback = main_app_callback
        self.user_perms = user_perms

        self.db_session = settings_service.settings_repo.db
        self.backup_manager = BackupManager()
        self.storage = StorageService()

        # Current User ID (Set by MainWindow)
        self.current_user_id = 1
        # Current Avatar (For MainWindow to read)
        self.current_avatar_path = None

        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # --- Sidebar (Tabs) ---
        self.tabs_list = QListWidget()
        self.tabs_list.setFixedWidth(220)
        self.tabs_list.setFocusPolicy(Qt.NoFocus)
        self.tabs_list.setStyleSheet(
            f"""
            QListWidget {{
                background-color: white;
                border-right: 1px solid {COLORS['border']};
                outline: none;
                padding-top: 20px;
            }}
            QListWidget::item {{
                height: 50px;
                padding-left: 15px;
                color: #555;
                border-left: 4px solid transparent;
                margin-bottom: 5px;
            }}
            QListWidget::item:selected {{
                background-color: #f0f7ff;
                color: {COLORS['primary']};
                border-left: 4px solid {COLORS['primary']};
                font-weight: bold;
            }}
            QListWidget::item:hover {{
                background-color: #f9f9f9;
            }}
        """
        )
        self.tabs_list.currentRowChanged.connect(self.switch_tab)
        layout.addWidget(self.tabs_list)

        # --- Content Area ---
        content_area = QWidget()
        content_layout = QVBoxLayout(content_area)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # Header
        self.lbl_header = QLabel("الإعدادات العامة")
        self.lbl_header.setStyleSheet(
            f"font-size: 24px; font-weight: bold; color: {COLORS['primary']}; padding: 20px 30px; background: white; border-bottom: 1px solid {COLORS['border']};"
        )
        content_layout.addWidget(self.lbl_header)

        # Stack
        self.pages_stack = QStackedWidget()
        content_layout.addWidget(self.pages_stack)

        layout.addWidget(content_area)

        # --- Initialize Tabs ---
        self.init_tabs()

    def init_tabs(self):
        # 1. General
        self.add_tab("عام", "fa5s.cog", GeneralTab(self.storage, self.settings_service))

        # 2. Printers
        self.add_tab("الطابعات", "fa5s.print", PrintersTab(self.storage))

        # 3. Services
        self.add_tab(
            "الخدمات", "fa5s.list", ServicesTab(self.booking_service.service_repo, self.gift_service)
        )

        # 4. Categories
        self.add_tab("الفئات", "fa5s.tags", CategoriesTab(self.booking_service.service_repo))

        # 5. Users (Admin Only)
        if self.user_perms == "all":
            self.add_tab("المستخدمين", "fa5s.users", UsersTab(self.auth_service))
            self.add_tab("سجل النظام", "fa5s.history", LogsTab(self.settings_service))
            self.add_tab(
                "النظام",
                "fa5s.server",
                SystemTab(
                    self.settings_service,
                    self.auth_service,
                    self.storage,
                    self.backup_manager,
                    self.db_session,
                    self.current_user_id,
                ),
            )

        # 6. Profile
        self.profile_tab = ProfileTab(self.auth_service, self.current_user_id)
        self.add_tab("الملف الشخصي", "fa5s.user-circle", self.profile_tab)

        # 7. Shortcuts
        self.add_tab(
            "الاختصارات",
            "fa5s.keyboard",
            ShortcutsTab(self.storage, self.main_app_callback),
        )

        # 8. Dashboard
        self.add_tab("لوحة التحكم", "fa5s.chart-pie", DashboardTab(self.storage))

        # Select first tab
        self.tabs_list.setCurrentRow(0)

    def add_tab(self, name, icon_name, widget):
        item = QListWidgetItem(name)
        item.setIcon(qta.icon(icon_name, color="#555"))
        item.setSizeHint(QSize(0, 50))
        self.tabs_list.addItem(item)
        self.pages_stack.addWidget(widget)

    def switch_tab(self, index):
        self.pages_stack.setCurrentIndex(index)
        self.lbl_header.setText(self.tabs_list.item(index).text())

        # Update current user id for profile tab if it changed
        if isinstance(self.pages_stack.currentWidget(), ProfileTab):
            self.pages_stack.currentWidget().current_user_id = self.current_user_id
            self.pages_stack.currentWidget().load_profile()

        # Update System Tab user id
        if isinstance(self.pages_stack.currentWidget(), SystemTab):
            self.pages_stack.currentWidget().current_user_id = self.current_user_id

        self.load_data()

    def load_data(self):
        # Refresh data for the active tab
        current_widget = self.pages_stack.currentWidget()
        if hasattr(current_widget, "load_data"):
            current_widget.load_data()
        elif hasattr(current_widget, "load_services"):
            current_widget.load_services()
        elif hasattr(current_widget, "load_categories"):
            current_widget.load_categories()
        elif hasattr(current_widget, "load_users"):
            current_widget.load_users()
        elif hasattr(current_widget, "load_logs"):
            current_widget.load_logs()
        elif hasattr(current_widget, "load_profile"):
            current_widget.current_user_id = self.current_user_id
            current_widget.load_profile()

    # Properties for backward compatibility or external access
    @property
    def chk_auto_backup(self):
        # Find SystemTab
        for i in range(self.pages_stack.count()):
            w = self.pages_stack.widget(i)
            if isinstance(w, SystemTab):
                return w.chk_auto_backup
        return None  # Should not happen if admin
