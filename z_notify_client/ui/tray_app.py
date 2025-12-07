import sys
import os
from PyQt5.QtWidgets import QSystemTrayIcon, QMenu, QAction, QApplication
from PyQt5.QtCore import QObject
import qtawesome as qta

# Add parent directory to path to import shared UI components
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from utils.system_helper import SystemHelper
from z_notify_client.interfaces import IReceiverService


class ReceiverTrayApp(QObject):
    def __init__(self, app: QApplication, service: IReceiverService):
        super().__init__()
        self.app = app
        self.service = service

        # Keep references to open dialogs to prevent GC
        self.dialogs = []

        self.init_ui()
        self.connect_signals()

        # Start Service
        self.service.start()
        self.show_notification("Z-Notify", "تم تشغيل خدمة استقبال الطلبات", "INFO")

    def init_ui(self):
        self.tray_icon = QSystemTrayIcon(self)

        # Use a default icon or qtawesome
        icon = qta.icon("fa5b.whatsapp", color="white")
        self.tray_icon.setIcon(icon)

        # Context Menu
        menu = QMenu()

        status_action = QAction("الحالة: متصل", self)
        status_action.setEnabled(False)
        menu.addAction(status_action)

        menu.addSeparator()

        exit_action = QAction("خروج", self)
        exit_action.triggered.connect(self.exit_app)
        menu.addAction(exit_action)

        self.tray_icon.setContextMenu(menu)
        self.tray_icon.show()

    def connect_signals(self):
        self.service.whatsapp_request_received.connect(self.open_whatsapp_dialog)
        self.service.notification_received.connect(self.show_notification)
        self.service.files_received.connect(self.handle_files_received)
        self.service.error_occurred.connect(
            lambda msg: self.show_notification("خطأ", msg, "ERROR")
        )

    def open_whatsapp_dialog(self, data):
        # Legacy support or if we still want dialog for simple requests
        # For now, we keep it but maybe we should use SystemHelper directly if no files?
        # The original code used WhatsAppDialog. Since we deleted/renamed it, we can't use it here.
        # But wait, I renamed the file but kept the class name in the new file?
        # No, I renamed the class to ImageProcessorDialog.
        # So WhatsAppDialog is gone.
        # If Receiver gets a "whatsapp_request" (simple request without files), what should happen?
        # It should probably just open WhatsApp directly.

        phone = data.get("phone")
        if phone:
            SystemHelper.open_whatsapp(phone)
            self.show_notification(
                "طلب واتساب", f"تم فتح واتساب للعميل: {data.get('name')}", "INFO"
            )

    def handle_files_received(self, files, metadata):
        # 1. Copy to Clipboard
        if files:
            success = SystemHelper.copy_files_to_clipboard(files)
            if not success:
                self.show_notification(
                    "تنبيه", "تم استلام الملفات ولكن فشل النسخ للحافظة.", "WARNING"
                )

        # 2. Open WhatsApp
        phone = metadata.get("phone")
        client = metadata.get("client_name", "Unknown")

        if phone:
            SystemHelper.open_whatsapp(phone)
            self.show_notification(
                "ملفات جديدة",
                f"تم استلام ملفات للعميل: {client}. جاهزة للصق!",
                "SUCCESS",
            )
        else:
            self.show_notification(
                "ملفات جديدة", f"تم استلام ملفات للعميل: {client}.", "SUCCESS"
            )

    def show_notification(self, title, message, level="INFO"):
        icon = QSystemTrayIcon.Information
        if level == "ERROR":
            icon = QSystemTrayIcon.Critical
        elif level == "WARNING":
            icon = QSystemTrayIcon.Warning

        self.tray_icon.showMessage(title, message, icon, 3000)

    def exit_app(self):
        self.service.stop()
        self.app.quit()
