from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QTableWidgetItem,
    QHeaderView,
    QDialog,
)
from PyQt5.QtCore import Qt, QDate, QThread, pyqtSignal
from .styles import COLORS
from .dialogs import AddExpenseDialog
from .components.cards import StatCard
from .components.toast import ToastNotification
from .components.modern import ModernButton, ModernTabWidget
from .widgets.modern_table import ModernTableWidget



class FinanceLoader(QThread):
    data_loaded = pyqtSignal(object)

    def __init__(self, container, target_date):
        super().__init__()
        self.container = container
        self.target_date = target_date

    def run(self):
        if not hasattr(self.container, "create_scope"):
            return

        scoped_container = self.container.create_scope()
        try:
            finance_service = scoped_container.finance_service
            
            rep = finance_service.get_daily_report(self.target_date)
            stats = finance_service.get_dashboard_stats()
            
            data = {
                "report": rep,
                "stats": stats
            }
            self.data_loaded.emit(data)
        except Exception as e:
            print(f"Error in FinanceLoader: {e}")
        finally:
            scoped_container.close()

class FinancePage(QWidget):
    def __init__(self, finance_service, user_perms="", container=None):
        super().__init__()
        self.service = finance_service
        self.perms_list = user_perms.split(",") if user_perms else []
        self.container = container
        self.loader = None
        self.init_ui()

    def has_perm(self, perm):
        if "all" in self.perms_list:
            return True
        for p in self.perms_list:
            if p == perm or p.startswith(perm + "."):
                return True
        return False

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # Header
        header = QHBoxLayout()
        lbl_title = QLabel("الإدارة المالية")
        lbl_title.setStyleSheet(
            f"font-size: 24px; font-weight: bold; color: {COLORS['primary']};"
        )
        header.addWidget(lbl_title)
        header.addStretch()

        # Date Filter (Global)
        from .components.unified_filter import UnifiedFilterWidget

        self.filter_widget = UnifiedFilterWidget(
            self, show_search=False, show_date_range=True
        )
        # We'll use start_date as the target date for daily report.

        self.filter_widget.filter_changed.connect(self.load_data)
        header.addWidget(self.filter_widget)

        layout.addLayout(header)

        # Tabs
        # Tabs
        self.tabs = ModernTabWidget()
        # Stylesheet handled by ModernTabWidget

        # 1. Overview Tab
        self.tab_overview = QWidget()
        self.init_overview_tab()
        self.tabs.addTab(self.tab_overview, "نظرة عامة")

        # 2. Transactions Tab
        self.tab_transactions = QWidget()
        self.init_transactions_tab()
        self.tabs.addTab(self.tab_transactions, "سجل المعاملات")

        # 3. Expenses Tab
        self.tab_expenses = QWidget()
        self.init_expenses_tab()
        self.tabs.addTab(self.tab_expenses, "المصروفات")

        layout.addWidget(self.tabs)

        # self.load_data() # Removed for lazy loading

    # --- Overview Tab ---
    def init_overview_tab(self):
        layout = QVBoxLayout(self.tab_overview)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Cards Row
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(20)

        self.card_income = StatCard("إجمالي الإيرادات", "0 ج.م", COLORS["success"])
        self.card_expense = StatCard("إجمالي المصروفات", "0 ج.م", COLORS["danger"])
        self.card_salaries = StatCard("الرواتب المدفوعة", "0 ج.م", COLORS["secondary"])
        self.card_net = StatCard("صافي الربح", "0 ج.م", COLORS["primary"])

        cards_layout.addWidget(self.card_income)
        cards_layout.addWidget(self.card_expense)
        cards_layout.addWidget(self.card_salaries)
        cards_layout.addWidget(self.card_net)

        layout.addLayout(cards_layout)
        layout.addStretch()

    # --- Transactions Tab ---
    def init_transactions_tab(self):
        layout = QVBoxLayout(self.tab_transactions)
        layout.setContentsMargins(15, 15, 15, 15)

        self.table_trans = ModernTableWidget(table_id="Finance_Transactions")
        # Configure Columns
        config = {0: QHeaderView.Stretch, 4: QHeaderView.Stretch}  # Desc  # Details
        self.table_trans.set_columns(
            ["البيان", "المبلغ", "النوع", "الوقت", "التفاصيل"], column_config=config
        )
        self.table_trans.set_row_config(height=50, interactive=True)

        layout.addWidget(self.table_trans)

    # --- Expenses Tab ---
    def init_expenses_tab(self):
        layout = QVBoxLayout(self.tab_expenses)
        layout.setContentsMargins(15, 15, 15, 15)

        # Controls
        controls = QHBoxLayout()
        btn_add = ModernButton(
            " تسجيل مصروف جديد ", icon_name="fa5s.plus-circle", btn_type="danger"
        )
        btn_add.clicked.connect(self.open_add_expense_dialog)

        if not self.has_perm("finance.add"):
            btn_add.setEnabled(False)

        controls.addWidget(btn_add)
        controls.addStretch()
        layout.addLayout(controls)

        # Table
        self.table_expenses = ModernTableWidget(table_id="Finance_Expenses")
        # Configure Columns
        config = {2: QHeaderView.Stretch, 4: 100}  # Desc  # Actions (Fixed Width)
        self.table_expenses.set_columns(
            ["البند", "المبلغ", "الوصف", "الوقت", "إجراءات"], column_config=config
        )
        self.table_expenses.set_row_config(height=50, interactive=True)

        layout.addWidget(self.table_expenses)

    # --- Logic ---
    # --- Logic ---
    def load_data(self, criteria=None):
        if criteria is None:
            criteria = self.filter_widget.get_criteria()

        target_date = criteria.get("start_date", QDate.currentDate().toPyDate())

        if self.container:
             # Use Background Loader
            if self.loader and self.loader.isRunning():
                # If loading same date, return? Or cancel and restart?
                # Simple logic: avoid spam
                return
            
            self.loader = FinanceLoader(self.container, target_date)
            self.loader.data_loaded.connect(self.on_data_loaded)
            self.loader.start()
        else:
            print("WARNING: FinancePage running in synchronous mode (No Container)")
            self._load_data_sync(target_date)

    def on_data_loaded(self, data):
        rep = data["report"]
        stats = data["stats"]
        self._update_ui(rep, stats)

    def _load_data_sync(self, target_date):
        rep = self.service.get_daily_report(target_date)
        stats = self.service.get_dashboard_stats()
        self._update_ui(rep, stats)

    def _update_ui(self, rep, stats):
        # 1. Overview
        income = stats["today_income"]
        expenses = rep["expenses"]
        salaries = rep["salaries"]
        net = income - (expenses + salaries)

        self.card_income.set_value(f"{income:,.2f} ج.م")
        self.card_expense.set_value(f"{expenses:,.2f} ج.م")
        self.card_salaries.set_value(f"{salaries:,.2f} ج.م")
        self.card_net.set_value(f"{net:,.2f} ج.م")

        # 2. Transactions
        self.table_trans.setRowCount(0)
        for i, item in enumerate(rep["transactions"]):
            self.table_trans.insertRow(i)
            self.table_trans.setItem(i, 0, QTableWidgetItem(item["desc"]))
            self.table_trans.setItem(i, 1, QTableWidgetItem(f"{item['amt']:,.2f}"))

            type_map = {"expense": "مصروف", "salary": "راتب"}
            type_item = QTableWidgetItem(type_map.get(item["type"], item["type"]))
            if item["type"] == "expense":
                type_item.setForeground(Qt.red)
            elif item["type"] == "salary":
                type_item.setForeground(Qt.blue)

            self.table_trans.setItem(i, 2, type_item)
            self.table_trans.setItem(i, 3, QTableWidgetItem(item["time"]))
            self.table_trans.setItem(i, 4, QTableWidgetItem(item["cat"]))

        # 3. Expenses
        self.table_expenses.setRowCount(0)
        # Filter only expenses from transactions
        exps = [t for t in rep["transactions"] if t["type"] == "expense"]
        for i, item in enumerate(exps):
            self.table_expenses.insertRow(i)
            self.table_expenses.setItem(i, 0, QTableWidgetItem(item["cat"]))
            self.table_expenses.setItem(i, 1, QTableWidgetItem(f"{item['amt']:,.2f}"))
            self.table_expenses.setItem(i, 2, QTableWidgetItem(item["desc"]))
            self.table_expenses.setItem(i, 3, QTableWidgetItem(item["time"]))

            # Actions
            self.table_expenses.add_action_buttons(
                i,
                4,
                [
                    {
                        "icon": "fa5s.edit",
                        "color": "#007bff",
                        "callback": lambda _, x=item["id"], c=item["cat"], a=item[
                            "amt"
                        ], d=item["desc"]: self.open_edit_expense(x, c, a, d),
                        "tooltip": "تعديل",
                    },
                    {
                        "icon": "fa5s.trash",
                        "color": "red",
                        "callback": lambda _, x=item["id"]: self.delete_expense(x),
                        "tooltip": "حذف",
                    },
                ],
            )

    def open_add_expense_dialog(self):
        # Get current date from TimeService
        current_date = self.service.time_service.get_current_time().date()
        dialog = AddExpenseDialog(self, initial_date=current_date)
        
        if dialog.exec_() == QDialog.Accepted:
            if self.service.add_expense(
                dialog.cat_text, dialog.amount_val, dialog.desc_text, date=dialog.date_val
            ):
                ToastNotification(
                    self, "تم", "تم تسجيل المصروف بنجاح", "SUCCESS"
                ).show_toast()
                self.load_data()
            else:
                ToastNotification(self, "خطأ", "فشل الحفظ", "ERROR").show_toast()

    def open_edit_expense(self, eid, cat, amt, desc):
        from .dialogs.edit_expense import EditExpenseDialog

        dialog = EditExpenseDialog(cat, amt, desc, self)

        if dialog.exec_() == QDialog.Accepted:
            if self.service.update_expense(
                eid, dialog.category, dialog.amount, dialog.description
            ):
                self.load_data()
                ToastNotification(
                    self, "تم", "تم التحديث بنجاح", "SUCCESS"
                ).show_toast()
            else:
                ToastNotification(self, "خطأ", "فشل التحديث", "ERROR").show_toast()

    def delete_expense(self, eid):
        from .dialogs.confirmation_dialog import ConfirmationDialog

        if (
            ConfirmationDialog(
                "تأكيد", "هل أنت متأكد من حذف هذا المصروف؟", self
            ).exec_()
            == QDialog.Accepted
        ):
            if self.service.delete_expense(eid):
                self.load_data()
                ToastNotification(self, "تم", "تم الحذف بنجاح", "SUCCESS").show_toast()
            else:
                ToastNotification(self, "خطأ", "فشل الحذف", "ERROR").show_toast()
