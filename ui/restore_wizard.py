from PyQt5.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QTreeWidget,
    QTreeWidgetItem,
    QLabel,
    QPushButton,
    QCheckBox,
    QFrame,
    QMessageBox,
    QSplitter,
    QProgressBar,
)
from PyQt5.QtGui import QBrush, QColor
from PyQt5.QtCore import Qt, QThread, pyqtSignal
import threading
import qtawesome as qta
from .styles import COLORS


class DriveLoader(QThread):
    loaded = pyqtSignal(list, str)  # items, parent_id

    def __init__(self, backup_manager, parent_id=None):
        super().__init__()
        self.backup_manager = backup_manager
        self.parent_id = parent_id

    def run(self):
        items = self.backup_manager.get_drive_children(self.parent_id)
        self.loaded.emit(items, self.parent_id)


class RestoreWorker(QThread):
    finished = pyqtSignal(bool, str)

    def __init__(self, backup_manager, db_session, folder_id, modules):
        super().__init__()
        self.backup_manager = backup_manager
        self.db_session = db_session
        self.folder_id = folder_id
        self.modules = modules

    def run(self):
        success, msg = self.backup_manager.restore_from_drive(
            self.db_session, self.folder_id, self.modules
        )
        self.finished.emit(success, msg)


class RestoreWizard(QDialog):
    def __init__(self, backup_manager, db_session, parent=None):
        super().__init__(parent)
        self.backup_manager = backup_manager
        self.db_session = db_session
        self.setWindowTitle("معالج استعادة البيانات")
        self.resize(900, 600)
        self.setLayoutDirection(Qt.RightToLeft)
        self.setStyleSheet(f"background-color: white; color: {COLORS['text']};")

        self.init_ui()
        self.load_root()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # Header
        header = QLabel("استعادة النسخ الاحتياطية من Google Drive")
        header.setStyleSheet(
            f"font-size: 18px; font-weight: bold; color: {COLORS['primary']}; margin-bottom: 10px;"
        )
        layout.addWidget(header)

        # Splitter
        splitter = QSplitter(Qt.Horizontal)

        # Left: Tree View
        self.tree = QTreeWidget()
        self.tree.setHeaderLabel("المجلدات (السنة > الشهر > اليوم)")
        self.tree.itemExpanded.connect(self.on_item_expanded)
        self.tree.itemClicked.connect(self.on_item_clicked)
        splitter.addWidget(self.tree)

        # Right: Details & Actions
        right_panel = QFrame()
        right_panel.setStyleSheet("background-color: #f9f9f9; border-radius: 8px;")
        r_layout = QVBoxLayout(right_panel)
        r_layout.setContentsMargins(20, 20, 20, 20)

        self.lbl_info = QLabel("اختر مجلد يوم لعرض التفاصيل")
        self.lbl_info.setWordWrap(True)
        self.lbl_info.setStyleSheet("font-size: 14px; color: #666;")
        r_layout.addWidget(self.lbl_info)

        r_layout.addSpacing(20)

        self.chk_trans = QCheckBox("سجل المعاملات (Transactions)")
        self.chk_emp = QCheckBox("الموظفين والحضور (Employees)")
        self.chk_fin = QCheckBox("المصروفات (Finance)")
        self.chk_set = QCheckBox("الإعدادات والمستخدمين (Settings)")

        for chk in [self.chk_trans, self.chk_emp, self.chk_fin, self.chk_set]:
            chk.setStyleSheet("font-size: 14px; padding: 5px;")
            chk.setEnabled(False)
            r_layout.addWidget(chk)

        r_layout.addStretch()

        self.btn_restore = QPushButton(" بدء الاستعادة")
        self.btn_restore.setIcon(qta.icon("fa5s.history", color="white"))
        self.btn_restore.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {COLORS['danger']}; color: white; 
                border-radius: 6px; padding: 10px; font-weight: bold; font-size: 14px;
            }}
            QPushButton:hover {{ opacity: 0.9; }}
            QPushButton:disabled {{ background-color: #ccc; }}
        """
        )
        self.btn_restore.setEnabled(False)
        self.btn_restore.clicked.connect(self.start_restore)
        r_layout.addWidget(self.btn_restore)

        self.btn_restore.clicked.connect(self.start_restore)
        r_layout.addWidget(self.btn_restore)

        # Legacy Restore Button
        self.btn_legacy = QPushButton(" استعادة من النظام القديم (Legacy)")
        self.btn_legacy.setIcon(qta.icon("fa5s.history", color="#666"))
        self.btn_legacy.setStyleSheet(
            "background: transparent; color: #666; border: none; text-align: left;"
        )
        self.btn_legacy.setCursor(Qt.PointingHandCursor)
        self.btn_legacy.clicked.connect(self.check_legacy_restore)
        r_layout.addWidget(self.btn_legacy)

        splitter.addWidget(right_panel)
        splitter.setSizes([400, 500])

        layout.addWidget(splitter)

        # Progress Bar
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        self.progress.setRange(0, 0)  # Indeterminate
        layout.addWidget(self.progress)

    def load_root(self):
        self.tree.clear()
        root = QTreeWidgetItem(self.tree)
        root.setText(0, "جاري التحميل...")

        self.loader = DriveLoader(self.backup_manager)  # Load Root
        self.loader.loaded.connect(self.on_root_loaded)
        self.loader.start()

    def on_root_loaded(self, items, parent_id):
        self.tree.clear()
        if not items:
            QMessageBox.warning(
                self,
                "تنبيه",
                "لم يتم العثور على مجلد النسخ الاحتياطي 'ZoomManagerBackup'.",
            )
            return

        # We expect 'ZoomManagerBackup' to be the root found by manager if parent_id is None
        # But get_drive_children returns children OF the root if parent_id is None passed to it?
        # Wait, my logic in manager: if no parent_id, it finds ZoomManagerBackup and returns ITS children.
        # So 'items' are the Years.

        for item in items:
            node = QTreeWidgetItem(self.tree)
            node.setText(0, item["name"])
            node.setData(0, Qt.UserRole, item)

            if item.get("type") == "error":
                node.setForeground(0, QBrush(QColor(COLORS["danger"])))
                node.setIcon(
                    0, qta.icon("fa5s.exclamation-circle", color=COLORS["danger"])
                )
            elif item["type"] == "folder":
                # Add dummy child to make it expandable
                QTreeWidgetItem(node)

    def on_item_expanded(self, item):
        # Check if dummy child exists
        if item.childCount() == 1 and item.child(0).text(0) == "":
            item.removeChild(item.child(0))  # Remove dummy

            data = item.data(0, Qt.UserRole)
            folder_id = data["id"]

            # Load children
            # We need to keep reference to loader to prevent GC?
            self.loader = DriveLoader(self.backup_manager, folder_id)
            self.loader.loaded.connect(
                lambda items, pid, p_item=item: self.on_children_loaded(items, p_item)
            )
            self.loader.start()
        elif item.childCount() == 1 and not item.child(0).data(0, Qt.UserRole):
            # Another check for dummy
            item.removeChild(item.child(0))
            data = item.data(0, Qt.UserRole)
            self.loader = DriveLoader(self.backup_manager, data["id"])
            self.loader.loaded.connect(
                lambda items, pid, p_item=item: self.on_children_loaded(items, p_item)
            )
            self.loader.start()

    def on_children_loaded(self, items, parent_item):
        for item in items:
            node = QTreeWidgetItem(parent_item)
            node.setText(0, item["name"])
            node.setData(0, Qt.UserRole, item)
            if item["type"] == "folder":
                QTreeWidgetItem(node)  # Dummy

    def on_item_clicked(self, item, column):
        data = item.data(0, Qt.UserRole)
        if not data:
            return

        # If it's a leaf folder (Day), enable options
        # We assume structure: Year > Month > Day
        # So depth should be 2 (Root is invisible, Year=0, Month=1, Day=2)
        # Actually tree root items are Years.

        # Let's check if it has files inside or if it is a "Day" folder.
        # Simple heuristic: If it has no folder children, or if we just let user decide.
        # Better: If user selects a node, we check if it's a "Day" folder.
        # How do we know? We can check if it contains Excel files.
        # But we don't want to fetch children on every click.

        # Let's assume user knows. If they click a folder, we enable checkboxes.
        # Ideally we should check if it has "Transactions.xlsx" etc.
        # For now, enable checkboxes if it's a folder.

        self.selected_folder_id = data["id"]
        self.lbl_info.setText(
            f"المجلد المحدد: {data['name']}\nتاريخ الإنشاء: {data.get('created', 'N/A')}"
        )

        for chk in [self.chk_trans, self.chk_emp, self.chk_fin, self.chk_set]:
            chk.setEnabled(True)
            chk.setChecked(True)  # Default Select All

        self.btn_restore.setEnabled(True)

    def start_restore(self):
        modules = []
        if self.chk_trans.isChecked():
            modules.append("Transactions")
        if self.chk_emp.isChecked():
            modules.append("Employees")
        if self.chk_fin.isChecked():
            modules.append("Finance")
        if self.chk_set.isChecked():
            modules.append("Settings")

        if not modules:
            QMessageBox.warning(
                self, "تنبيه", "يرجى اختيار قسم واحد على الأقل للاستعادة."
            )
            return

        reply = QMessageBox.question(
            self,
            "تأكيد خطير",
            "هل أنت متأكد تماماً؟\nسيتم مسح البيانات الحالية للأقسام المختارة واستبدالها بالنسخة الاحتياطية.\nلا يمكن التراجع عن هذا الإجراء!",
            QMessageBox.Yes | QMessageBox.No,
        )

        if reply == QMessageBox.Yes:
            self.progress.setVisible(True)
            self.btn_restore.setEnabled(False)
            self.tree.setEnabled(False)

            self.worker = RestoreWorker(
                self.backup_manager, self.db_session, self.selected_folder_id, modules
            )
            self.worker.finished.connect(self.on_restore_finished)
            self.worker.start()

    def on_restore_finished(self, success, msg):
        self.progress.setVisible(False)
        self.tree.setEnabled(True)
        self.btn_restore.setEnabled(True)

        if success:
            QMessageBox.information(self, "تم بنجاح", msg)
            self.accept()  # Close wizard
        else:
            QMessageBox.critical(self, "خطأ", msg)

    def check_legacy_restore(self):
        legacy_file = self.backup_manager.scan_legacy_backup()
        if legacy_file:
            reply = QMessageBox.question(
                self,
                "نسخة قديمة",
                f"تم العثور على نسخة بالنظام القديم بتاريخ {legacy_file.get('createdTime')}.\nهل تريد استعادتها؟ (سيتم مسح البيانات الحالية)",
                QMessageBox.Yes | QMessageBox.No,
            )
            if reply == QMessageBox.Yes:
                self.progress.setVisible(True)
                self.btn_legacy.setEnabled(False)
                # We can reuse RestoreWorker or create a simple thread
                # For simplicity, let's run it here (blocking) or quick thread
                # Ideally thread.
                threading.Thread(
                    target=self._run_legacy_restore, args=(legacy_file["id"],)
                ).start()
        else:
            QMessageBox.information(
                self,
                "تنبيه",
                "لم يتم العثور على ملف 'ZoomManager_Report' في Google Drive.",
            )

    def _run_legacy_restore(self, file_id):
        self.legacy_worker = LegacyRestoreWorker(
            self.backup_manager, self.db_session, file_id
        )
        self.legacy_worker.finished.connect(self.on_restore_finished)
        self.legacy_worker.start()


class LegacyRestoreWorker(QThread):
    finished = pyqtSignal(bool, str)

    def __init__(self, manager, session, file_id):
        super().__init__()
        self.manager = manager
        self.session = session
        self.file_id = file_id

    def run(self):
        success, msg = self.manager.restore_legacy_backup(self.session, self.file_id)
        self.finished.emit(success, msg)
