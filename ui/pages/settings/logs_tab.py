from PyQt5.QtWidgets import (
    QVBoxLayout,
    QHBoxLayout,
    QTableWidgetItem,
    QFileDialog,
    QDialog,
)
from PyQt5.QtCore import QTimer
import csv
import datetime
from ui.components.modern import ModernButton
from ui.widgets.modern_table import ModernTableWidget
from ui.dialogs.confirmation_dialog import ConfirmationDialog
from .base_tab import BaseSettingsTab


class LogsTab(BaseSettingsTab):
    def __init__(self, settings_repo):
        super().__init__()
        self.repo = settings_repo
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # Header with Refresh and Actions
        top_bar = QHBoxLayout()

        btn_refresh = ModernButton(
            " تحديث السجل ", icon_name="fa5s.sync-alt", btn_type="primary"
        )
        btn_refresh.clicked.connect(self.load_logs)
        top_bar.addWidget(btn_refresh)

        btn_clear = ModernButton(
            " مسح السجل ", icon_name="fa5s.trash", btn_type="danger"
        )
        btn_clear.clicked.connect(self.clear_logs)
        top_bar.addWidget(btn_clear)

        btn_export = ModernButton(
            " تصدير (CSV) ", icon_name="fa5s.file-csv", btn_type="success"
        )
        btn_export.clicked.connect(self.export_logs)
        top_bar.addWidget(btn_export)

        top_bar.addStretch()
        layout.addLayout(top_bar)

        # Table
        self.table_logs = ModernTableWidget(table_id="Settings_Logs")
        self.table_logs.set_columns(["الوقت", "المستخدم", "الحدث", "التفاصيل"])
        layout.addWidget(self.table_logs)

        # Load data initially
        QTimer.singleShot(1000, self.load_logs)

    def load_logs(self):
        self.table_logs.setRowCount(0)
        logs = self.repo.get_activity_logs(limit=100)

        for i, log in enumerate(logs):
            self.table_logs.insertRow(i)
            self.table_logs.setItem(i, 0, QTableWidgetItem(str(log.timestamp)))
            self.table_logs.setItem(i, 1, QTableWidgetItem(log.user_name))
            self.table_logs.setItem(i, 2, QTableWidgetItem(log.action_type))
            self.table_logs.setItem(i, 3, QTableWidgetItem(log.details))

    def clear_logs(self):
        if (
            ConfirmationDialog(
                "تأكيد المسح",
                "هل أنت متأكد من مسح جميع سجلات النظام؟ لا يمكن التراجع عن هذا الإجراء.",
                self,
            ).exec_()
            == QDialog.Accepted
        ):
            if self.repo.clear_activity_logs():
                self.load_logs()
                self.show_toast("تم", "تم مسح السجل بنجاح", "SUCCESS")
            else:
                self.show_toast("خطأ", "فشل مسح السجل", "ERROR")

    def export_logs(self):
        logs = self.repo.get_activity_logs(limit=10000)  # Get all/more
        if not logs:
            self.show_toast("تنبيه", "لا توجد سجلات للتصدير", "WARNING")
            return

        path, _ = QFileDialog.getSaveFileName(
            self,
            "تصدير السجل",
            f"system_logs_{datetime.date.today()}.csv",
            "CSV Files (*.csv)",
        )
        if path:
            try:
                with open(path, "w", newline="", encoding="utf-8-sig") as f:
                    writer = csv.writer(f)
                    writer.writerow(["ID", "Time", "User", "Action", "Details"])
                    for log in logs:
                        writer.writerow(
                            [
                                log.id,
                                log.timestamp,
                                log.user_name,
                                log.action_type,
                                log.details,
                            ]
                        )
                self.show_toast("تم", "تم التصدير بنجاح", "SUCCESS")
            except Exception as e:
                self.show_toast("خطأ", f"فشل التصدير: {e}", "ERROR")
