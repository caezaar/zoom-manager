from PyQt5.QtWidgets import QVBoxLayout, QLabel, QTableWidgetItem, QPushButton, QDialog
from PyQt5.QtCore import Qt
from ui.widgets.modern_table import ModernTableWidget
from ui.dialogs import ShortcutDialog
from ui.styles import COLORS
from .base_tab import BaseSettingsTab


class ShortcutsTab(BaseSettingsTab):
    def __init__(self, storage_service, main_app_callback=None):
        super().__init__()
        self.storage = storage_service
        self.main_app_callback = main_app_callback
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        lbl = QLabel("تخصيص اختصارات لوحة المفاتيح")
        lbl.setStyleSheet(
            "font-weight: bold; font-size: 16px; color: #2c3e50; margin-bottom: 10px;"
        )
        layout.addWidget(lbl)

        self.shortcut_table = ModernTableWidget(table_id="Settings_Shortcuts")
        self.shortcut_table.set_columns(["الإجراء", "الاختصار الحالي", "تعديل"])
        layout.addWidget(self.shortcut_table)

        self.load_shortcuts()

    def load_shortcuts(self):
        self.shortcut_table.setRowCount(0)

        # Default Shortcuts
        defaults = {
            "toggle_fullscreen": "F11",
            "save": "Ctrl+S",
            "new_booking": "Ctrl+N",
            "refresh": "F5",
            "close_dialog": "Esc",
            "print": "Ctrl+P",
        }

        # Load from Storage
        saved_shortcuts = (
            self.storage.load_custom_data("Settings", "shortcuts.json", quiet=True) or {}
        )

        # Merge
        final_shortcuts = defaults.copy()
        final_shortcuts.update(saved_shortcuts)

        # Display Names
        names = {
            "toggle_fullscreen": "ملء الشاشة / استعادة",
            "save": "حفظ البيانات",
            "new_booking": "حجز جديد",
            "refresh": "تحديث البيانات",
            "close_dialog": "إغلاق النوافذ",
            "print": "طباعة الفاتورة",
        }

        row = 0
        for action, key in final_shortcuts.items():
            self.shortcut_table.insertRow(row)
            self.shortcut_table.setItem(
                row, 0, QTableWidgetItem(names.get(action, action))
            )
            self.shortcut_table.setItem(row, 1, QTableWidgetItem(key))

            btn_edit = QPushButton("تغيير")
            btn_edit.setCursor(Qt.PointingHandCursor)
            btn_edit.setStyleSheet(
                f"color: {COLORS['primary']}; font-weight: bold; border: 1px solid {COLORS['border']}; border-radius: 4px; padding: 2px 10px;"
            )
            btn_edit.clicked.connect(
                lambda _, a=action, k=key: self.edit_shortcut(a, k)
            )
            self.shortcut_table.setCellWidget(row, 2, btn_edit)

            row += 1

    def edit_shortcut(self, action, current_key):
        dialog = ShortcutDialog(action, current_key, self)
        if dialog.exec_() == QDialog.Accepted:
            new_key = dialog.recorded_key
            if new_key:
                # Load existing, update, save
                current_shortcuts = (
                    self.storage.load_custom_data("Settings", "shortcuts.json", quiet=True) or {}
                )
                current_shortcuts[action] = new_key

                if self.storage.save_custom_data(
                    "Settings", "shortcuts.json", current_shortcuts
                ):
                    self.load_shortcuts()
                    self.show_toast("تم", "تم تحديث الاختصار بنجاح", "SUCCESS")
                    # Notify main app to reload shortcuts
                    if self.main_app_callback:
                        self.main_app_callback()
                else:
                    self.show_toast("خطأ", "فشل حفظ الاختصار", "ERROR")
