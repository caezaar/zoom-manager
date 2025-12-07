from PyQt5.QtWidgets import (
    QVBoxLayout,
    QHBoxLayout,
    QCheckBox,
    QLabel,
    QSpinBox,
    QFrame,
    QInputDialog,
    QLineEdit,
)
from PyQt5.QtCore import Qt
import datetime
from ui.components.modern import ModernButton
from ui.styles import COLORS
from ui.restore_wizard import RestoreWizard
from .base_tab import BaseSettingsTab


class SystemTab(BaseSettingsTab):
    def __init__(
        self,
        settings_repo,
        auth_repo,
        storage_service,
        backup_manager,
        db_session,
        current_user_id=1,
    ):
        super().__init__()
        self.repo = settings_repo
        self.auth_repo = auth_repo
        self.storage = storage_service
        self.backup_manager = backup_manager
        self.db_session = db_session
        self.current_user_id = current_user_id
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # --- Card 1: Backup & Sync ---
        card_backup = self.create_group("النسخ الاحتياطي والمزامنة")
        l_backup = card_backup.layout()

        # Auto Backup
        self.chk_auto_backup = QCheckBox("تفعيل النسخ الاحتياطي التلقائي عند الإغلاق")
        self.chk_auto_backup.setChecked(
            self.repo.get_setting("auto_backup", "false") == "true"
        )
        self.chk_auto_backup.setStyleSheet("font-size: 14px; margin-bottom: 10px;")
        self.chk_auto_backup.stateChanged.connect(self.save_system_settings)
        l_backup.addWidget(self.chk_auto_backup)

        # Auto Minimize Sidebar
        self.chk_auto_min = QCheckBox(
            "تصغير القائمة الجانبية تلقائياً عند فتح الإعدادات"
        )
        self.chk_auto_min.setChecked(
            self.repo.get_setting("auto_minimize_sidebar", "false") == "true"
        )
        self.chk_auto_min.setStyleSheet("font-size: 14px; margin-bottom: 10px;")
        self.chk_auto_min.stateChanged.connect(self.save_system_settings)
        l_backup.addWidget(self.chk_auto_min)

        btn_local = ModernButton(
            " إنشاء نسخة احتياطية محلية", icon_name="fa5s.hdd", btn_type="primary"
        )
        btn_local.clicked.connect(self.run_local_backup)

        btn_cloud = ModernButton(
            " مزامنة مع Google Drive",
            icon_name="fa5b.google-drive",
            btn_type="secondary",
        )
        btn_cloud.clicked.connect(self.run_cloud_sync)

        l_backup.addWidget(btn_local)
        l_backup.addWidget(btn_cloud)

        # OAuth2 Instructions
        lbl_oauth_info = QLabel(
            "تنبيه: يجب وضع ملف 'client_secret.json' في مجلد البرنامج لتفعيل المزامنة."
        )
        lbl_oauth_info.setStyleSheet(
            "color: #e67e22; font-size: 12px; margin-top: 10px; font-weight: bold;"
        )
        l_backup.addWidget(lbl_oauth_info)

        layout.addWidget(card_backup)

        # --- Card 1.2: Network Settings (Z-Notify) ---
        card_network = self.create_group("إعدادات الشبكة (Z-Notify)")
        l_network = card_network.layout()

        # Receiver Mode (Designer)
        self.chk_receiver_mode = QCheckBox("تفعيل وضع المستقبل (جهاز المصمم)")
        self.chk_receiver_mode.setStyleSheet(
            "font-size: 14px; font-weight: bold; color: #2c3e50;"
        )
        self.chk_receiver_mode.setToolTip(
            "قم بتفعيل هذا الخيار إذا كان هذا الجهاز هو جهاز المصمم الذي سيستقبل الطلبات."
        )
        self.chk_receiver_mode.stateChanged.connect(self.save_system_settings)
        l_network.addWidget(self.chk_receiver_mode)

        # Designer IP (Receptionist)
        ip_row = QHBoxLayout()
        lbl_ip = QLabel("عنوان IP جهاز المصمم:")
        self.txt_designer_ip = QLineEdit()
        self.txt_designer_ip.setPlaceholderText("مثال: 192.168.1.10")
        self.txt_designer_ip.setToolTip(
            "أدخل عنوان IP الخاص بجهاز المصمم لإرسال الطلبات إليه."
        )
        ip_row.addWidget(lbl_ip)
        ip_row.addWidget(self.txt_designer_ip)
        l_network.addLayout(ip_row)

        layout.addWidget(card_network)

        # --- Card 1.5: Dashboard Settings ---
        card_dash = self.create_group("تخصيص لوحة التحكم")
        l_dash = card_dash.layout()

        dash_row = QHBoxLayout()
        dash_row.addWidget(QLabel("عرض الحجوزات القادمة خلال (أيام):"))
        self.spin_featured_days = QSpinBox()
        self.spin_featured_days.setRange(1, 3650)
        self.spin_featured_days.setValue(365)  # Default
        self.spin_featured_days.setSuffix(" يوم")
        dash_row.addWidget(self.spin_featured_days)
        dash_row.addStretch()
        l_dash.addLayout(dash_row)

        layout.addWidget(card_dash)

        # Save Button for System Settings (Explicit)
        btn_save_sys = ModernButton(
            " حفظ إعدادات النظام ", icon_name="fa5s.save", btn_type="success"
        )
        btn_save_sys.clicked.connect(self.save_system_settings_explicit)
        btn_save_sys.setCursor(Qt.PointingHandCursor)

        layout.addWidget(btn_save_sys)

        # --- Card 2: Restore ---
        card_restore = self.create_group("استعادة البيانات")
        l_restore = card_restore.layout()
        l_restore.addWidget(QLabel("يمكنك استعادة النسخ الاحتياطية من Google Drive."))

        btn_restore = ModernButton(
            " تشغيل معالج الاستعادة (Restore Wizard)",
            icon_name="fa5s.magic",
            btn_type="secondary",
        )
        btn_restore.clicked.connect(self.open_restore_wizard)
        l_restore.addWidget(btn_restore)

        layout.addWidget(card_restore)

        # --- Card 3: Danger Zone ---
        card_danger = QFrame()
        card_danger.setStyleSheet(
            f"""
            QFrame {{
                border: 1px solid {COLORS['danger']};
                border-radius: 8px;
                background-color: #fff5f5;
            }}
        """
        )
        l_danger = QVBoxLayout(card_danger)

        lbl_danger = QLabel("منطقة الخطر")
        lbl_danger.setStyleSheet(
            f"font-size: 16px; font-weight: bold; color: {COLORS['danger']}; margin-bottom: 10px;"
        )
        l_danger.addWidget(lbl_danger)

        lbl_warn = QLabel(
            "تنبيه: هذا الإجراء سيقوم بحذف جميع البيانات (العملاء، المعاملات، الحسابات) ولا يمكن التراجع عنه."
        )
        lbl_warn.setWordWrap(True)
        lbl_warn.setStyleSheet("color: #c0392b; margin-bottom: 10px;")
        l_danger.addWidget(lbl_warn)

        btn_reset = ModernButton(
            " تصفير النظام (Factory Reset)",
            icon_name="fa5s.exclamation-triangle",
            btn_type="danger",
        )
        btn_reset.clicked.connect(self.factory_reset)
        btn_reset.setCursor(Qt.PointingHandCursor)
        l_danger.addWidget(btn_reset)

        layout.addWidget(card_danger)
        layout.addStretch()

        self.load_system_settings()

    def load_system_settings(self):
        try:
            data = self.storage.load_custom_data("Settings", "system.json") or {}

            self.chk_auto_backup.setChecked(data.get("auto_backup", "False") == "True")
            self.chk_auto_min.setChecked(
                data.get("auto_minimize_sidebar", "False") == "True"
            )
            self.spin_featured_days.setValue(
                int(data.get("dashboard_featured_days", 365))
            )

            # Network
            self.chk_receiver_mode.setChecked(
                data.get("is_receiver_node", "False") == "True"
            )
            self.txt_designer_ip.setText(data.get("designer_ip", ""))
        except Exception as e:
            print(f"Error loading system settings: {e}")

    def save_system_settings(self):
        try:
            settings = {
                "auto_backup": str(self.chk_auto_backup.isChecked()),
                "auto_minimize_sidebar": str(self.chk_auto_min.isChecked()),
                "dashboard_featured_days": str(self.spin_featured_days.value()),
                "is_receiver_node": str(self.chk_receiver_mode.isChecked()),
                "designer_ip": self.txt_designer_ip.text(),
            }

            self.storage.save_custom_data("Settings", "system.json", settings)

            # Sync to DB (Source of Truth for MainWindow)
            self.repo.update_setting("auto_backup", settings["auto_backup"])
            self.repo.update_setting(
                "auto_minimize_sidebar", settings["auto_minimize_sidebar"]
            )
            self.repo.update_setting(
                "dashboard_featured_days", settings["dashboard_featured_days"]
            )
            self.repo.update_setting("is_receiver_node", settings["is_receiver_node"])
            self.repo.update_setting("designer_ip", settings["designer_ip"])

            # Update Sidebar Live
            if self.window() and hasattr(self.window(), "sidebar"):
                self.window().sidebar.auto_minimize = self.chk_auto_min.isChecked()

        except Exception as e:
            print(f"Error saving system settings: {e}")

    def save_system_settings_explicit(self):
        self.save_system_settings()
        self.show_toast("تم", "تم حفظ إعدادات النظام بنجاح", "SUCCESS")

    def run_local_backup(self):
        success, msg = self.backup_manager.create_local_backup()
        if success:
            # Update Status Bar
            if self.window():
                if hasattr(self.window(), "lbl_backup_status"):
                    self.window().lbl_backup_status.setText(
                        f"آخر نسخ محلي: {datetime.datetime.now().strftime('%I:%M %p')}"
                    )
                if hasattr(self.window(), "show_notification"):
                    self.window().show_notification("نسخ احتياطي", msg, "SUCCESS")
        else:
            if self.window() and hasattr(self.window(), "show_notification"):
                self.window().show_notification(
                    "خطأ", f"فشل النسخ الاحتياطي: {msg}", "ERROR"
                )

    def run_cloud_sync(self):
        if self.window() and hasattr(self.window(), "start_background_upload"):
            self.window().start_background_upload()
        else:
            # Fallback
            success, msg = self.backup_manager.sync_daily_backup(self.db_session)
            if success:
                self.show_toast("نجاح", msg, "SUCCESS")
            else:
                self.show_toast("خطأ", msg, "ERROR")

    def open_restore_wizard(self):
        wizard = RestoreWizard(self.backup_manager, self.db_session, self)
        wizard.exec_()

    def factory_reset(self):
        # 1. Admin Password Check
        pwd, ok = QInputDialog.getText(
            self, "تأكيد الأمان", "أدخل كلمة مرورك للمتابعة:", QLineEdit.Password
        )
        if not ok:
            return

        if not self.auth_repo.verify_password(self.current_user_id, pwd):
            self.show_toast("خطأ", "كلمة المرور غير صحيحة.", "ERROR")
            return

        # 2. Type to Confirm
        confirm_word, ok2 = QInputDialog.getText(
            self, "تأكيد نهائي", "لإتمام العملية، اكتب كلمة 'حذف' في المربع أدناه:"
        )
        if not ok2 or confirm_word != "حذف":
            if ok2:
                self.show_toast(
                    "إلغاء", "لم يتم كتابة كلمة التأكيد بشكل صحيح.", "WARNING"
                )
            return

        # 3. Final Execution
        try:
            from database.models import Order, OrderItem, Attendance, Expense

            # Delete transactional data
            self.db_session.query(OrderItem).delete()
            self.db_session.query(Order).delete()
            self.db_session.query(Attendance).delete()
            self.db_session.query(Expense).delete()

            self.db_session.commit()
            self.show_toast("تم", "تم تصفير النظام بنجاح.", "SUCCESS")
        except Exception as e:
            self.db_session.rollback()
            self.show_toast("خطأ", f"حدث خطأ أثناء التصفير: {str(e)}", "ERROR")
