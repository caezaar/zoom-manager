from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QTableWidgetItem,
    QHeaderView,
    QDialog,
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QColor
from .styles import COLORS
from .dialogs import EmployeeHistoryDialog, AddEmployeeDialog
from .components.toast import ToastNotification
from .components.modern import ModernButton, ModernTabWidget
from .widgets.modern_table import ModernTableWidget


class EmployeesPage(QWidget):
    def __init__(self, employee_service, user_perms=""):
        super().__init__()
        self.service = employee_service
        self.my_perms = user_perms.split(",") if user_perms else []
        self.init_ui()

    def has_perm(self, perm):
        return "all" in self.my_perms or perm in self.my_perms

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # Tabs
        self.tabs = ModernTabWidget()
        # Stylesheet handled by ModernTabWidget

        self.tab_attendance = QWidget()
        self.init_attendance_tab()

        self.tab_management = QWidget()
        self.init_management_tab()

        if self.has_perm("employees.attendance"):
            self.tabs.addTab(self.tab_attendance, "  سجل الحضور اليومي  ")

        if self.has_perm("employees.management"):
            self.tabs.addTab(self.tab_management, "  الإدارة والرواتب  ")

        layout.addWidget(self.tabs)

    # ==========================
    # 1. Attendance Tab
    # ==========================
    def init_attendance_tab(self):
        layout = QVBoxLayout(self.tab_attendance)
        layout.setContentsMargins(15, 15, 15, 15)

        # Auto Refresh
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.load_attendance_data)
        self.timer.start(30000)

        # Header with Refresh Button
        header_layout = QHBoxLayout()
        header_layout.addStretch()
        btn_refresh = ModernButton(
            " تحديث ", icon_name="fa5s.sync-alt", btn_type="secondary"
        )
        btn_refresh.clicked.connect(self.load_attendance_data)
        header_layout.addWidget(btn_refresh)
        layout.addLayout(header_layout)

        self.table_att = ModernTableWidget(table_id="Employees_Attendance")

        # Config
        config = {
            0: QHeaderView.Stretch,  # Name
            1: QHeaderView.Stretch,  # Status
            2: 160,  # Actions (Fixed)
        }
        self.table_att.set_columns(["الموظف", "الحالة", "تسجيل"], column_config=config)
        self.table_att.set_row_config(height=50, interactive=True)

        layout.addWidget(self.table_att)

        self.table_att.cellClicked.connect(self.handle_att_cell_click)

        # self.load_attendance_data() # Removed for lazy loading

    def handle_att_cell_click(self, row, col):
        if col == 0:  # Name column
            item = self.table_att.item(row, 0)
            if item:
                emp_id = item.data(Qt.UserRole)
                emp_name = item.text()
                if emp_id:
                    self.show_history(emp_id, emp_name)

    def load_attendance_data(self):
        self.table_att.setRowCount(0)
        employees = self.service.get_all_employees()

        for row_idx, emp in enumerate(employees):
            self.table_att.insertRow(row_idx)

            # Name
            name_item = QTableWidgetItem(emp.name)
            name_item.setData(Qt.UserRole, emp.id)
            name_item.setForeground(QColor(COLORS["primary"]))
            font = name_item.font()
            font.setUnderline(True)
            font.setBold(True)
            name_item.setFont(font)
            name_item.setToolTip("اضغط لعرض السجل")

            self.table_att.setItem(row_idx, 0, name_item)

            # Status
            status_text = "---"
            if hasattr(self.service, "get_today_status"):
                is_present, time_str = self.service.get_today_status(emp.id)
                if is_present:
                    status_text = f"حضور ({time_str})"
                else:
                    status_text = "لم يسجل"

            item_status = QTableWidgetItem(status_text)
            item_status.setTextAlignment(Qt.AlignCenter)
            if "حضور" in status_text:
                item_status.setForeground(Qt.darkGreen)
                item_status.setFont(font)  # Bold
            self.table_att.setItem(row_idx, 1, item_status)

            # Action Button
            if "حضور" in status_text:
                lbl_done = QLabel("تم التسجيل")
                lbl_done.setStyleSheet("color: gray; font-weight: bold;")
                lbl_done.setAlignment(Qt.AlignCenter)
                self.table_att.setCellWidget(row_idx, 2, lbl_done)
            else:
                self.table_att.add_action_buttons(
                    row_idx,
                    2,
                    [
                        {
                            "icon": "fa5s.check",
                            "color": "#28a745",
                            "callback": lambda _, eid=emp.id, r=emp.daily_rate, nm=emp.name: self.mark_attendance(
                                eid, r, nm
                            ),
                            "tooltip": "تسجيل حضور",
                        }
                    ],
                )

    def mark_attendance(self, emp_id, rate, name):
        success, msg = self.service.register_attendance(emp_id, rate)
        if success:
            if self.window():
                ToastNotification(
                    self.window(),
                    "تم",
                    f"تم تسجيل حضور ({name}) بنجاح\nالساعة: {msg}",
                    "SUCCESS",
                ).show_toast()
            self.load_attendance_data()
            if hasattr(self, "load_management_data"):
                self.load_management_data()
        else:
            if self.window():
                ToastNotification(self.window(), "تنبيه", msg, "WARNING").show_toast()

    # ==========================
    # 2. Management Tab
    # ==========================
    def init_management_tab(self):
        layout = QVBoxLayout(self.tab_management)
        layout.setContentsMargins(15, 15, 15, 15)

        # Controls
        controls_layout = QHBoxLayout()
        btn_add = ModernButton(
            " موظف جديد ", icon_name="fa5s.user-plus", btn_type="primary"
        )
        btn_add.setFixedWidth(160)
        btn_add.clicked.connect(self.open_add_employee_dialog)
        controls_layout.addWidget(btn_add)
        controls_layout.addStretch()
        layout.addLayout(controls_layout)

        self.table_mgmt = ModernTableWidget(table_id="Employees_Management")

        # Config
        config = {
            0: QHeaderView.Stretch,  # Name
            1: QHeaderView.Stretch,  # Rate
            2: QHeaderView.Stretch,  # Balance
            3: QHeaderView.Stretch,  # Day Off
            4: 200,  # Actions (Fixed)
        }
        self.table_mgmt.set_columns(
            ["الموظف", "اليومية", "الرصيد", "الإجازة", "إجراءات"], column_config=config
        )
        self.table_mgmt.set_row_config(height=50, interactive=True)

        layout.addWidget(self.table_mgmt)

        self.table_mgmt.cellClicked.connect(self.handle_cell_click)

        # self.load_management_data() # Removed for lazy loading

    def handle_cell_click(self, row, col):
        if col == 0:
            item = self.table_mgmt.item(row, 0)
            if item:
                emp_id = item.data(Qt.UserRole)
                emp_name = item.text()
                if emp_id:
                    self.show_history(emp_id, emp_name)

    def load_management_data(self):
        self.table_mgmt.setRowCount(0)
        employees = self.service.get_all_employees()

        for row_idx, emp in enumerate(employees):
            self.table_mgmt.insertRow(row_idx)

            name_item = QTableWidgetItem(emp.name)
            name_item.setData(Qt.UserRole, emp.id)
            name_item.setForeground(QColor(COLORS["primary"]))
            font = name_item.font()
            font.setUnderline(True)
            font.setBold(True)
            name_item.setFont(font)
            name_item.setToolTip("اضغط لعرض السجل")

            self.table_mgmt.setItem(row_idx, 0, name_item)
            self.table_mgmt.setItem(
                row_idx, 1, QTableWidgetItem(str(int(emp.daily_rate)))
            )

            bal_item = QTableWidgetItem(f"{emp.current_balance}")
            bal_item.setTextAlignment(Qt.AlignCenter)
            if emp.current_balance > 1000:
                bal_item.setForeground(Qt.red)
            elif emp.current_balance > 0:
                bal_item.setForeground(Qt.darkGreen)
            self.table_mgmt.setItem(row_idx, 2, bal_item)

            self.table_mgmt.setItem(row_idx, 3, QTableWidgetItem(emp.weekly_day_off))

            # Actions
            self.table_mgmt.add_action_buttons(
                row_idx,
                4,
                [
                    {
                        "icon": "fa5s.history",
                        "color": "#17a2b8",
                        "callback": lambda _, eid=emp.id, en=emp.name: self.show_history(
                            eid, en
                        ),
                        "tooltip": "سجل الحضور",
                    },
                    {
                        "icon": "fa5s.hand-holding-usd",
                        "color": "#28a745",
                        "callback": lambda _, eid=emp.id, n=emp.name, b=emp.current_balance: self.open_pay_dialog(
                            eid, n, b
                        ),
                        "tooltip": "صرف نقدية",
                    },
                    {
                        "icon": "fa5s.trash",
                        "color": "#dc3545",
                        "callback": lambda _, eid=emp.id, nm=emp.name: self.delete_employee(
                            eid, nm
                        ),
                        "tooltip": "حذف الموظف",
                    },
                ],
            )

    def show_history(self, emp_id, emp_name):
        history = self.service.get_employee_attendance_history(emp_id)
        dialog = EmployeeHistoryDialog(emp_name, history, self)
        dialog.exec_()

    # --- Popups ---
    def open_add_employee_dialog(self):
        dialog = AddEmployeeDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            if self.service.add_employee(
                dialog.emp_name, dialog.emp_rate, dialog.emp_day
            ):
                if self.window():
                    ToastNotification(
                        self.window(), "نجاح", "تمت إضافة الموظف بنجاح", "SUCCESS"
                    ).show_toast()
                self.load_attendance_data()
                self.load_management_data()
            else:
                if self.window():
                    ToastNotification(
                        self.window(), "خطأ", "حدث خطأ أثناء الحفظ", "ERROR"
                    ).show_toast()

    def open_pay_dialog(self, eid, name, current_bal):
        from .dialogs.input_amount_dialog import InputAmountDialog

        dialog = InputAmountDialog(
            f"صرف نقدية لـ {name}", "المبلغ المراد صرفه", current_bal, self
        )

        if dialog.exec_() == QDialog.Accepted:
            amount = dialog.amount_value
            if self.service.pay_employee(eid, amount):
                if self.window():
                    ToastNotification(
                        self.window(), "تم", "تم تسجيل عملية الصرف بنجاح", "SUCCESS"
                    ).show_toast()
                self.load_management_data()
            else:
                if self.window():
                    ToastNotification(
                        self.window(), "خطأ", "فشلت عملية الصرف", "ERROR"
                    ).show_toast()

    def delete_employee(self, eid, name):
        from .dialogs.confirmation_dialog import ConfirmationDialog

        dialog = ConfirmationDialog(
            "تأكيد الحذف", f"هل أنت متأكد من حذف الموظف ({name}) وكل سجلاته؟", self
        )

        if dialog.exec_() == QDialog.Accepted:
            self.service.delete_employee(eid)
            if self.window():
                ToastNotification(
                    self.window(), "تم", "تم حذف الموظف بنجاح", "SUCCESS"
                ).show_toast()
            self.load_attendance_data()
            self.load_management_data()
