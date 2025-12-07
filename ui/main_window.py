from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
    QStackedWidget,
    QGraphicsOpacityEffect,
    QDialog,
    QAction,
)
from PyQt5.QtCore import (
    Qt,
    QTimer,
    QThread,
    pyqtSignal,
    QPoint,
    QPropertyAnimation,
    QEasingCurve,
    QSize,
)
from PyQt5.QtGui import QColor, QIcon
from qfluentwidgets import (
    FluentWindow,
    NavigationItemPosition,
    FluentIcon as FIF,
    SplashScreen,
)
import qtawesome as qta

from .styles import COLORS
# from .sidebar import Sidebar  # Deprecated
from .notifications import NotificationManager
# from .components.title_bar import TitleBar # Deprecated

from .dialogs.image_processor_dialog import ImageProcessorDialog

# استيراد الصفحات
from .home_page import HomePage
from .booking_page import BookingPage
from .orders_page import OrdersPage
from .employees_page import EmployeesPage
from .finance_page import FinancePage
from .settings_page import SettingsPage
from .review_page import ReviewPage
from .archive_page import ArchivePage


class BackupWorker(QThread):
    finished = pyqtSignal(bool, str)

    def __init__(self, backup_manager, db_session):
        super().__init__()
        self.backup_manager = backup_manager
        self.db_session = db_session

    def run(self):
        success, msg = self.backup_manager.sync_daily_backup(self.db_session)
        self.finished.emit(success, msg)


class NetworkChecker(QThread):
    connection_status = pyqtSignal(bool)

    def run(self):
        import socket

        try:
            socket.create_connection(("8.8.8.8", 53), timeout=3)
            self.connection_status.emit(True)
        except OSError:
            self.connection_status.emit(False)


class MainWindow(FluentWindow):
    def __init__(self, user_data):
        super().__init__()

        # بيانات المستخدم المسجل
        self.current_user = user_data
        if self.current_user:
            self.display_name = self.current_user[1]
            self.user_perms = self.current_user[2]
            # Check if avatar exists in tuple
            self.user_avatar = (
                self.current_user[3] if len(self.current_user) > 3 else None
            )
        else:
            self.display_name = "Admin"
            self.user_perms = "all"
            self.user_avatar = None

        self.logout_requested = False
        self.active_bindings = []
        self.pending_upload = False  # Flag for smart retry

        self.setWindowTitle("Z-Manager - نظام إدارة الاستديو الاحترافي")
        self.resize(1280, 800)
        self.setMinimumSize(400, 300)
        
        # FluentWindow Setup
        self.navigationInterface.setExpandWidth(250)
        # self.setWindowIcon(QIcon("assets/logo.png")) # TODO: Add logo

        # --- Service Container ---
        from services.container import ServiceContainer
        self.container = ServiceContainer()
        self.container.init_network_services()

        # Aliases for compatibility
        self.booking_service = self.container.booking_service
        self.finance_service = self.container.finance_service
        self.gift_service = self.container.gift_service
        self.employee_service = self.container.employee_service
        self.settings_service = self.container.settings_service
        self.auth_service = self.container.auth_service
        
        # Network Services
        self.net_provider = self.container.net_provider
        self.file_transfer_service = self.container.file_transfer_service
        self.notif_service = self.container.notif_service
        self.notif_service.request_received.connect(self.handle_network_request)

        self.db_session = self.container.db_session

        # --- Shortcuts ---
        from ui.managers import ShortcutManager

        self.shortcut_manager = ShortcutManager(self, self.settings_service)

        # --- Time Travel Control ---
        from ui.widgets.time_travel_control import TimeTravelControl
        self.time_travel_control = TimeTravelControl(self.container.time_service, self)
        self.time_travel_control.setVisible(self.settings_service.time_travel_enabled)
        
        # Add to Title Bar
        # FluentWindow has a titleBar which is a TitleBar widget.
        # We can add widgets to it.
        self.titleBar.layout().insertWidget(0, self.time_travel_control, 0, Qt.AlignLeft)
        self.titleBar.layout().insertSpacing(1, 20) # Add some spacing

        # Connect Settings Change Signal (we need a signal in SettingsService or just listen to toggle)
        # Since SettingsPage updates SettingsService directly, we can listen to a signal if we added one,
        # or just rely on the SettingsPage to call a refresh method on MainWindow?
        # The plan said "Listen for settings changes".
        # Let's add a method `update_time_travel_visibility` that SettingsPage can call, 
        # or better, have SettingsService emit a signal.
        # For now, let's expose a method here.

        # Register Callbacks
        self.shortcut_manager.register_callback(
            "toggle_fullscreen", self.toggle_fullscreen
        )
        self.shortcut_manager.register_callback("save", self.handle_global_save)
        self.shortcut_manager.register_callback("new_booking", self.open_new_booking)
        self.shortcut_manager.register_callback("refresh", self.refresh_current_page)
        self.shortcut_manager.register_callback(
            "close_dialog", self.close_active_dialog
        )
        self.shortcut_manager.register_callback("print", self.handle_print)

        # Initialize UI (Fluent Interfaces)
        self.init_window()

        self.shortcut_manager.load_and_apply_shortcuts()
        
        # Connect Time Travel Signal
        self.container.time_service.time_travel_toggled.connect(self.on_time_travel_toggled)
        
        # Connect StackedWidget Change Signal
        self.stackedWidget.currentChanged.connect(self.on_current_interface_changed)

    def init_window(self):
        # 1. Create Pages
        self.home_page = HomePage(
            self.booking_service,
            self.finance_service,
            self.settings_service,
            self.current_user,
            container=self.container,
        )
        self.home_page.setObjectName("home_page")

        self.booking_page = BookingPage(self.booking_service, self.finance_service)
        self.booking_page.setObjectName("booking_page")
        self.booking_page.booking_saved.connect(
            lambda: self.switchTo(self.orders_page)
        )

        self.orders_page = OrdersPage(
            container=self.container,
            booking_service=self.booking_service,
            finance_service=self.finance_service,
            current_user=self.current_user,
            enable_tabs=False,
            enable_all_tab=True,
            notification_service=self.notif_service,
            file_transfer_service=self.file_transfer_service,
        )
        self.orders_page.setObjectName("orders_page")

        self.employees_page = EmployeesPage(
            self.employee_service, user_perms=self.user_perms
        )
        self.employees_page.setObjectName("employees_page")

        self.finance_page = FinancePage(self.finance_service, user_perms=self.user_perms, container=self.container)
        self.finance_page.setObjectName("finance_page")

        self.settings_page = SettingsPage(
            self.settings_service,
            auth_service=self.auth_service,
            booking_service=self.booking_service,
            gift_service=self.gift_service,
            main_app_callback=self.refresh_shortcuts,
            user_perms=self.user_perms,
        )
        self.settings_page.setObjectName("settings_page")
        # Pass current user ID
        if self.current_user:
            self.settings_page.current_user_id = self.current_user[0]
        else:
            self.settings_page.current_user_id = 1

        self.review_page = ReviewPage(
            self.booking_service, self.finance_service, current_user=self.current_user
        )
        self.review_page.setObjectName("review_page")

        # Custom Tabs for Bookings Page
        custom_tabs = [
            {"keywords": ["wedding", "زفاف"], "label": "صور زفاف"},
            {"keywords": ["video", "فيديو", "normal"], "label": "فيديو"},
        ]
        self.bookings_page = OrdersPage(
            container=self.container,
            booking_service=self.booking_service,
            finance_service=self.finance_service,
            current_user=self.current_user,
            enable_tabs=True,
            enable_all_tab=False,
            custom_tabs=custom_tabs,
            notification_service=self.notif_service,
            file_transfer_service=self.file_transfer_service,
        )
        self.bookings_page.setObjectName("bookings_page")

        self.archive_page = ArchivePage(
            self.container, self.booking_service, self.finance_service, self.current_user
        )
        self.archive_page.setObjectName("archive_page")

        # 2. Add Interfaces to Navigation
        # Note: We check permissions before adding
        
        # Home
        self.addSubInterface(self.home_page, FIF.HOME, "نظرة عامة")

        # New Booking
        if self.auth_service.has_permission(self.user_perms, "new_booking"):
            self.addSubInterface(self.booking_page, FIF.ADD, "حجز جديد")

        # Bookings (Calendar/List)
        if self.auth_service.has_permission(self.user_perms, "bookings"):
            self.addSubInterface(self.bookings_page, FIF.CALENDAR, "الحجوزات")

        # Orders (Transactions)
        if self.auth_service.has_permission(self.user_perms, "orders"):
            self.addSubInterface(self.orders_page, FIF.SHOPPING_CART, "المعاملات")

        # Archive
        if self.auth_service.has_permission(self.user_perms, "archive"):
            self.addSubInterface(self.archive_page, FIF.HISTORY, "الأرشيف")

        # Review
        if self.auth_service.has_permission(self.user_perms, "review"):
            self.addSubInterface(self.review_page, FIF.EDIT, "المراجعة")

        # Employees
        if self.auth_service.has_permission(self.user_perms, "employees"):
            self.addSubInterface(self.employees_page, FIF.PEOPLE, "الموظفين")

        # Finance
        if self.auth_service.has_permission(self.user_perms, "finance"):
            self.addSubInterface(self.finance_page, FIF.TAG, "المالية")

        # Settings
        if self.auth_service.has_permission(self.user_perms, "settings"):
            self.addSubInterface(
                self.settings_page, FIF.SETTING, "الإعدادات", NavigationItemPosition.BOTTOM
            )

        # Profile Card
        from .components.profile_card import ProfileCard
        role_name = "Admin" if "all" in self.user_perms else "User"
        self.profile_card = ProfileCard(
            display_name=self.display_name,
            role=role_name,
            avatar_path=self.user_avatar,
            parent=self.navigationInterface
        )
        self.profile_card.logout_requested.connect(self.logout)
        self.profile_card.notifications_requested.connect(self.sidebar_notifications_clicked)
        
        # Add to bottom of navigation
        self.navigationInterface.addWidget(
            routeKey="profile_card",
            widget=self.profile_card,
            onClick=self.on_profile_clicked,
            position=NavigationItemPosition.BOTTOM
        )




        # 4. Timers & Services
        self.conn_timer = QTimer(self)
        self.conn_timer.timeout.connect(self.check_connection)
        self.conn_timer.start(10000)
        self.check_connection()

        self.notif_service.start_service()

        # Initial Load (Lazy)
        QTimer.singleShot(100, self.home_page.load_data)

    def on_current_interface_changed(self, index):
        widget = self.stackedWidget.widget(index)
        
        # Auto Minimize Sidebar Logic (Settings Page)
        # if widget == self.settings_page:
        #     # FluentWindow handles this differently, maybe we don't need to force minimize
        #     pass

        if widget == self.home_page:
            self.home_page.load_data()
        elif widget == self.booking_page:
            self.booking_page.refresh_data()
        elif widget == self.orders_page:
            self.orders_page.load_data()
        elif widget == self.employees_page:
            if hasattr(self.employees_page, "load_attendance_data"):
                self.employees_page.load_attendance_data()
            if hasattr(self.employees_page, "load_management_data"):
                self.employees_page.load_management_data()
        elif widget == self.finance_page:
            self.finance_page.load_data()
        elif widget == self.settings_page:
            self.settings_page.load_data()
        elif widget == self.review_page:
            self.review_page.filter_days(10)
        elif widget == self.bookings_page:
            self.bookings_page.load_data()
        elif widget == self.archive_page:
            self.archive_page.update_calendar_colors(
                self.archive_page.calendar.yearShown(),
                self.archive_page.calendar.monthShown(),
            )

    def refresh_shortcuts(self):
        """Called by SettingsPage when shortcuts are changed."""
        self.shortcut_manager.load_and_apply_shortcuts()

    def handle_global_save(self):
        print("Global Save Triggered")
        current_widget = self.stackedWidget.currentWidget()
        if hasattr(current_widget, "save_data"):
            current_widget.save_data()
        elif hasattr(current_widget, "save_changes"):
            current_widget.save_changes()

    def open_new_booking(self):
        self.switchTo(self.booking_page)

    def refresh_current_page(self):
        # Refresh logic depending on active page
        pass

    def close_active_dialog(self):
        pass

    def handle_print(self):
        print("Print Triggered")

    def toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def check_connection(self):
        if hasattr(self, "net_checker") and self.net_checker is not None:
            if self.net_checker.isRunning():
                return
            else:
                self.net_checker = None

        self.net_checker = NetworkChecker()
        self.net_checker.connection_status.connect(self.update_connection_status)
        self.net_checker.finished.connect(self.on_net_check_finished)
        self.net_checker.start()

    def on_net_check_finished(self):
        if hasattr(self, "net_checker") and self.net_checker:
            self.net_checker.deleteLater()
            self.net_checker = None

    def update_connection_status(self, is_connected):
        if is_connected and self.pending_upload:
            self.show_notification(
                "استعادة الاتصال",
                "تم استعادة الإنترنت. جاري رفع النسخة المعلقة... 📂",
                "INFO",
            )
            self.start_background_upload()

    def start_background_upload(self):
        self.pending_upload = False
        
        # Create Worker
        self.worker = BackupWorker(self.settings_page.backup_manager, self.db_session)
        self.worker.finished.connect(self.on_upload_finished)
        self.worker.start()

    def on_upload_finished(self, success, msg):
        if success:
            self.show_notification("تم بنجاح", msg, "SUCCESS")
        else:
            self.show_notification("خطأ", msg, "ERROR")

    def show_notification(self, title, message, type="INFO"):
        NotificationManager().show(self, title, message, type)

    def handle_network_request(self, payload):
        # Show Notification
        self.show_notification(
            "طلب واتساب جديد", f"العميل: {payload.get('name')}", "INFO"
        )

        # Open Image Processor Dialog
        sender_ip = payload.get("__sender_ip__")
        dialog = ImageProcessorDialog(
            self,
            client_name=payload.get("name"),
            phone=payload.get("phone"),
            order_id=payload.get("order_id"),
            file_transfer_service=self.file_transfer_service,
            target_ip=sender_ip,
        )
        dialog.exec_()

    def on_profile_clicked(self):
        # Maybe toggle collapse or show menu?
        pass

    def sidebar_notifications_clicked(self):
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

    def logout(self):
        from .dialogs.confirmation_dialog import ConfirmationDialog

        dialog = ConfirmationDialog(
            "تسجيل الخروج", "هل أنت متأكد من تسجيل الخروج؟", self
        )
        if dialog.exec_() == QDialog.Accepted:
            self.logout_requested = True
            self.close()

    def confirm_exit(self):
        from .dialogs.confirmation_dialog import ConfirmationDialog

        dialog = ConfirmationDialog(
            "إغلاق البرنامج", "هل تريد حقاً إغلاق البرنامج؟", self
        )
        if dialog.exec_() == QDialog.Accepted:
            self.logout_requested = False
            self.close()

    def closeEvent(self, event):
        if not self.logout_requested:
             pass

        if (
            hasattr(self, "settings_page")
            and self.settings_page.chk_auto_backup.isChecked()
        ):
            self.settings_page.backup_manager.create_local_backup()

        if (
            hasattr(self, "net_checker")
            and self.net_checker
            and self.net_checker.isRunning()
        ):
            self.net_checker.quit()
            self.net_checker.wait()

        if hasattr(self, "container"):
            self.container.close()

        event.accept()

    def refresh_avatar(self):
        # TODO: Implement avatar update in NavigationInterface
        pass

    def maximize_restore(self):
        # Handled by FluentWindow
        pass

    def update_time_travel_visibility(self):
        """Called when settings change."""
        enabled = self.settings_service.time_travel_enabled
        self.time_travel_control.setVisible(enabled)

    def on_time_travel_toggled(self, is_active, current_time):
        """
        Updates the UI to indicate Time Travel Mode is active.
        """
        if is_active:
            # Add an amber border to the window or change title bar style
            self.setStyleSheet(
                f"""
                MainWindow {{
                    border: 4px solid #ffaa00;
                }}
                """
            )
            self.setWindowTitle(f"Z-Manager [TIME TRAVEL: {current_time.strftime('%Y-%m-%d')}]")
        else:
            # Reset style
            self.setStyleSheet("")
            self.setWindowTitle("Z-Manager - نظام إدارة الاستديو الاحترافي")

