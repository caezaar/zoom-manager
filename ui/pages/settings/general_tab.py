from PyQt5.QtWidgets import QVBoxLayout, QHBoxLayout, QLabel, QFormLayout
from PyQt5.QtWidgets import QVBoxLayout, QHBoxLayout, QLabel, QFormLayout
from qfluentwidgets import SwitchButton
from ui.components.modern import ModernButton, ModernLineEdit
from ui.styles import COLORS
from .base_tab import BaseSettingsTab


class GeneralTab(BaseSettingsTab):
    def __init__(self, storage_service, settings_service):
        super().__init__()
        self.storage = storage_service
        self.settings_service = settings_service
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Title
        lbl = QLabel("البيانات الأساسية للاستوديو")
        lbl.setStyleSheet(
            f"font-size: 18px; font-weight: bold; color: {COLORS['primary']}; margin-bottom: 10px;"
        )
        layout.addWidget(lbl)

        form_layout = QFormLayout()
        form_layout.setSpacing(15)

        self.txt_studio_name = ModernLineEdit(placeholder="اسم الاستوديو")
        form_layout.addRow("اسم الاستوديو:", self.txt_studio_name)

        self.txt_studio_subtitle = ModernLineEdit(placeholder="وصف مختصر (تحت الاسم)")
        form_layout.addRow("الوصف:", self.txt_studio_subtitle)

        self.txt_studio_phone = ModernLineEdit(placeholder="رقم الهاتف")
        form_layout.addRow("رقم الهاتف:", self.txt_studio_phone)

        self.txt_studio_phone = ModernLineEdit(placeholder="رقم الهاتف")
        form_layout.addRow("رقم الهاتف:", self.txt_studio_phone)

        # Time Travel Toggle
        self.toggle_time_travel = SwitchButton()
        self.toggle_time_travel.setOnText("مفعل")
        self.toggle_time_travel.setOffText("معطل")
        form_layout.addRow("وضع السفر عبر الزمن (Time Travel):", self.toggle_time_travel)

        layout.addLayout(form_layout)
        layout.addStretch()

        # Save Button
        btn_save = ModernButton(
            " حفظ التغييرات ", icon_name="fa5s.save", btn_type="success"
        )
        btn_save.clicked.connect(self.save_general_settings)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(btn_save)
        layout.addLayout(btn_layout)

        self.load_general_settings()

    def load_general_settings(self):
        try:
            data = self.storage.load_custom_data("Settings", "general.json") or {}

            self.txt_studio_name.setText(data.get("studio_name", "STUDIO PRO"))
            self.txt_studio_subtitle.setText(data.get("studio_subtitle", ""))
            self.txt_studio_name.setText(data.get("studio_name", "STUDIO PRO"))
            self.txt_studio_subtitle.setText(data.get("studio_subtitle", ""))
            self.txt_studio_phone.setText(data.get("studio_phone", ""))
            
            # Load Time Travel setting
            self.toggle_time_travel.setChecked(self.settings_service.time_travel_enabled)
        except Exception as e:
            print(f"Error loading general settings: {e}")

    def save_general_settings(self):
        try:
            settings = {
                "studio_name": self.txt_studio_name.text(),
                "studio_subtitle": self.txt_studio_subtitle.text(),
                "studio_phone": self.txt_studio_phone.text(),
            }

            if self.storage.save_custom_data("Settings", "general.json", settings):
                self.show_toast("تم", "تم حفظ البيانات بنجاح", "SUCCESS")

                # Notify Main Window to update title if needed
                if self.window() and hasattr(self.window(), "update_window_title"):
                    self.window().update_window_title()
                
                if self.window() and hasattr(self.window(), "update_time_travel_visibility"):
                    self.window().update_time_travel_visibility()
            
                # Save Time Travel setting (only if file save succeeded, to be safe)
                self.settings_service.time_travel_enabled = self.toggle_time_travel.isChecked()
            
            else:
                self.show_toast("خطأ", "فشل الحفظ", "ERROR")

        except Exception as e:
            self.show_toast("خطأ", f"فشل الحفظ: {str(e)}", "ERROR")
