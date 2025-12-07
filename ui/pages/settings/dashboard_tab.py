from PyQt5.QtWidgets import QVBoxLayout, QHBoxLayout, QLabel, QCheckBox
from ui.components.modern import ModernButton
from .base_tab import BaseSettingsTab


class DashboardTab(BaseSettingsTab):
    def __init__(self, storage_service):
        super().__init__()
        self.storage = storage_service
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        lbl = QLabel("تخصيص لوحة التحكم (Dashboard)")
        lbl.setStyleSheet(
            "font-weight: bold; font-size: 16px; color: #2c3e50; margin-bottom: 10px;"
        )
        layout.addWidget(lbl)

        # Cards Visibility
        group = self.create_group("ظهور البطاقات العلوية")
        gl = group.layout()

        self.chk_card_income = QCheckBox("إيراد اليوم")
        self.chk_card_orders = QCheckBox("حجوزات اليوم")
        self.chk_card_pending = QCheckBox("قيد التنفيذ")
        self.chk_card_staff = QCheckBox("حضور الموظفين")

        gl.addWidget(self.chk_card_income)
        gl.addWidget(self.chk_card_orders)
        gl.addWidget(self.chk_card_pending)
        gl.addWidget(self.chk_card_staff)

        layout.addWidget(group)
        layout.addStretch()

        # Save Button
        btn_save = ModernButton(
            " حفظ التغييرات ", icon_name="fa5s.save", btn_type="success"
        )
        btn_save.clicked.connect(self.save_dashboard_settings)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(btn_save)
        layout.addLayout(btn_layout)

        self.load_dashboard_settings()

    def load_dashboard_settings(self):
        try:
            data = self.storage.load_custom_data("Settings", "dashboard.json", quiet=True) or {}

            self.chk_card_income.setChecked(
                data.get("dash_card_income", "true") == "true"
            )
            self.chk_card_orders.setChecked(
                data.get("dash_card_orders", "true") == "true"
            )
            self.chk_card_pending.setChecked(
                data.get("dash_card_pending", "true") == "true"
            )
            self.chk_card_staff.setChecked(
                data.get("dash_card_staff", "true") == "true"
            )
        except Exception as e:
            print(f"Error loading dashboard settings: {e}")

    def save_dashboard_settings(self):
        try:
            settings = {
                "dash_card_income": str(self.chk_card_income.isChecked()).lower(),
                "dash_card_orders": str(self.chk_card_orders.isChecked()).lower(),
                "dash_card_pending": str(self.chk_card_pending.isChecked()).lower(),
                "dash_card_staff": str(self.chk_card_staff.isChecked()).lower(),
            }

            if self.storage.save_custom_data("Settings", "dashboard.json", settings):
                self.show_toast("تم", "تم حفظ إعدادات لوحة التحكم", "SUCCESS")
            else:
                self.show_toast("خطأ", "فشل الحفظ", "ERROR")
        except Exception as e:
            self.show_toast("خطأ", f"فشل الحفظ: {str(e)}", "ERROR")
