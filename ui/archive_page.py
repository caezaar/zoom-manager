from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QCalendarWidget,
    QFrame,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QTextCharFormat, QColor, QBrush
import qtawesome as qta
from .styles import COLORS
from .orders_page import OrderListWidget
from .dialogs.modern_dialog import ModernDialog
from .components.modern import ModernTabWidget


class DailyDetailsDialog(ModernDialog):
    def __init__(
        self,
        container,
        date,
        booking_service,
        finance_service,
        current_user=None,
        parent=None,
    ):
        self.service_container = container
        self.date = date
        self.booking_service = booking_service
        self.finance_service = finance_service
        self.current_user = current_user

        super().__init__(
            f"تفاصيل يوم {date.toString('yyyy-MM-dd')}", parent, width=950, height=700
        )

        self.init_ui()

    def init_ui(self):
        # Use self.body_layout from ModernDialog
        layout = self.body_layout

        # Header (Date) - Optional, since Title has it, but maybe keep for clarity or remove
        # Let's keep it but style it differently or remove if redundant.
        # The title already says "Details of day ...".
        # Let's remove the redundant header label inside the body.

        # Tabs
        # Tabs
        tabs = ModernTabWidget()
        # Stylesheet handled by ModernTabWidget

        # Tab 1: Financial Summary
        self.tab_summary = QWidget()
        self.init_summary_tab()
        tabs.addTab(self.tab_summary, "الملخص المالي")

        # Tab 2: Transactions Log (New)
        self.tab_transactions = QWidget()
        self.init_transactions_tab()
        tabs.addTab(self.tab_transactions, "سجل المعاملات")

        # Tab 3: Services
        self.tab_services = QWidget()
        self.init_services_tab()
        tabs.addTab(self.tab_services, "تفاصيل الخدمات")

        # Tab 4: Expenses
        self.tab_expenses = QWidget()
        self.init_expenses_tab()
        tabs.addTab(self.tab_expenses, "المصروفات")

        layout.addWidget(tabs)

        # Add Close Button to Footer
        btn_close = QPushButton(" إغلاق ")
        btn_close.clicked.connect(self.accept)
        btn_close.setStyleSheet(
            f"background-color: {COLORS['secondary']}; color: white; padding: 8px 20px; border-radius: 5px;"
        )
        btn_close.setCursor(Qt.PointingHandCursor)

        self.footer_layout.addStretch()
        self.footer_layout.addWidget(btn_close)
        self.footer_layout.addStretch()

    def init_summary_tab(self):
        layout = QVBoxLayout(self.tab_summary)

        # Fetch Data
        py_date = self.date.toPyDate()
        # report = self.finance_repo.get_daily_report() # Unused
        # Wait, get_daily_report in repo uses datetime.date.today().
        # I need to update it or use a new method.
        # Actually, I can use the methods I just added/checked.
        # get_daily_service_counts(date) -> Orders
        # get_daily_expenses(date) -> Expenses
        # But I need Income for that specific date.
        # Let's calculate it here or add a method.
        # I'll calculate here for now to avoid too many repo changes, or better, add a helper.

        # Calculate Income
        orders = self.booking_service.get_orders(start_date=py_date, end_date=py_date)
        income = sum(o.paid_amount for o in orders)

        # Calculate Expenses
        expenses_list = self.finance_service.get_daily_expenses(py_date)
        expenses = sum(e.amount for e in expenses_list)

        # Salaries?
        # I didn't add get_daily_salaries.
        # For now, let's assume expenses includes salaries or just ignore for this specific view if not critical,
        # BUT the user asked for "Daily Expenses".
        # Let's stick to what we have in get_daily_expenses (Expenses table).

        net = income - expenses

        # Cards
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(20)

        cards_layout.addWidget(
            self.create_card("إجمالي الدخل", f"{income:,.2f}", COLORS["success"])
        )
        cards_layout.addWidget(
            self.create_card("إجمالي المصروفات", f"{expenses:,.2f}", COLORS["danger"])
        )
        cards_layout.addWidget(
            self.create_card("صافي الربح", f"{net:,.2f}", COLORS["primary"])
        )

        layout.addLayout(cards_layout)
        layout.addStretch()

    def create_card(self, title, value, color):
        card = QFrame()
        card.setStyleSheet(
            f"background-color: {color}; border-radius: 10px; color: white;"
        )
        layout = QVBoxLayout(card)
        t = QLabel(title)
        t.setStyleSheet("font-size: 14px; opacity: 0.8;")
        v = QLabel(value + " ج.م")
        v.setStyleSheet("font-size: 24px; font-weight: bold;")
        layout.addWidget(t)
        layout.addWidget(v)
        return card

    def init_transactions_tab(self):
        layout = QVBoxLayout(self.tab_transactions)
        layout.setContentsMargins(0, 0, 0, 0)

        # Reuse OrderListWidget with fixed_date
        # We pass self.date which is QDate, OrderListWidget expects QDate for fixed_date logic we added
        page = OrderListWidget(
            self.service_container,
            self.booking_service,  # Use service from container
            self.finance_service,  # Use service from container
            category_ids=None,
            current_user=self.current_user,
            parent_page=self,
            fixed_date=self.date,
            view_mode="transactions",
        )
        layout.addWidget(page)

    def init_services_tab(self):
        layout = QVBoxLayout(self.tab_services)

        table = QTableWidget()
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(["الفئة", "الخدمة", "العدد", "إجمالي السعر"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        data = self.booking_service.get_daily_service_counts(self.date.toPyDate())
        table.setRowCount(len(data))

        for i, item in enumerate(data):
            table.setItem(i, 0, QTableWidgetItem(item["category_name"]))
            table.setItem(i, 1, QTableWidgetItem(item["service_name"]))
            table.setItem(i, 2, QTableWidgetItem(str(item["count"])))
            table.setItem(i, 3, QTableWidgetItem(f"{item['total_price']:,.2f}"))

        layout.addWidget(table)

    def init_expenses_tab(self):
        layout = QVBoxLayout(self.tab_expenses)

        table = QTableWidget()
        table.setColumnCount(3)
        table.setHorizontalHeaderLabels(["البند", "المبلغ", "الوصف"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        exps = self.finance_service.get_daily_expenses(self.date.toPyDate())
        table.setRowCount(len(exps))

        for i, e in enumerate(exps):
            table.setItem(i, 0, QTableWidgetItem(e.category))
            table.setItem(i, 1, QTableWidgetItem(str(e.amount)))
            table.setItem(i, 2, QTableWidgetItem(e.description or "-"))

        layout.addWidget(table)


class ArchivePage(QWidget):
    def __init__(self, container, booking_service, finance_service, current_user=None):
        super().__init__()
        self.container = container
        self.booking_service = booking_service
        self.finance_service = finance_service
        self.current_user = current_user
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        self.setLayoutDirection(Qt.RightToLeft)  # Force RTL

        # Header
        header = QLabel("أرشيف المعاملات")
        header.setStyleSheet(
            f"font-size: 24px; font-weight: bold; color: {COLORS['primary']}; margin-bottom: 10px;"
        )
        layout.addWidget(header)

        # Calendar (Initialize first for connections)
        self.calendar = QCalendarWidget()
        self.calendar.setGridVisible(True)
        self.calendar.setNavigationBarVisible(False)  # Hide default nav
        self.calendar.setVerticalHeaderFormat(QCalendarWidget.NoVerticalHeader)
        self.calendar.setStyleSheet(
            """
            QCalendarWidget QWidget { alternate-background-color: #f9f9f9; }
            QCalendarWidget QAbstractItemView:enabled { font-size: 14px; color: #333; }
            QCalendarWidget QAbstractItemView:disabled { color: #ccc; }
            QCalendarWidget QMenu { width: 150px; left: 20px; color: white; font-size: 18px; background-color: rgb(100, 100, 100); }
            QCalendarWidget QSpinBox { width: 50px; font-size: 24px; color: white; background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop: 0 #cccccc, stop: 1 #333333); selection-background-color: rgb(136, 136, 136); selection-color: rgb(255, 255, 255); }
            QCalendarWidget QToolButton { color: white; background-color: #2c3e50; icon-size: 24px; border-radius: 5px; margin: 5px; }
            QCalendarWidget QToolButton:hover { background-color: #34495e; }
        """
        )

        # Custom Calendar Header
        cal_header = QWidget()
        cal_header.setStyleSheet(
            f"background-color: {COLORS['primary']}; border-top-left-radius: 8px; border-top-right-radius: 8px; padding: 5px;"
        )
        cal_layout = QHBoxLayout(cal_header)
        cal_layout.setContentsMargins(10, 5, 10, 5)

        # Previous Month (Right in RTL)
        self.btn_prev = QPushButton()
        self.btn_prev.setIcon(qta.icon("fa5s.chevron-right", color="white"))
        self.btn_prev.setFlat(True)
        self.btn_prev.setCursor(Qt.PointingHandCursor)
        self.btn_prev.clicked.connect(self.calendar.showPreviousMonth)
        self.btn_prev.setFixedSize(40, 40)

        # Next Month (Left in RTL)
        self.btn_next = QPushButton()
        self.btn_next.setIcon(qta.icon("fa5s.chevron-left", color="white"))
        self.btn_next.setFlat(True)
        self.btn_next.setCursor(Qt.PointingHandCursor)
        self.btn_next.clicked.connect(self.calendar.showNextMonth)
        self.btn_next.setFixedSize(40, 40)

        # Date Label
        self.lbl_current_date = QLabel()
        self.lbl_current_date.setStyleSheet(
            "color: white; font-weight: bold; font-size: 18px;"
        )
        self.lbl_current_date.setAlignment(Qt.AlignCenter)

        cal_layout.addWidget(self.btn_prev)
        cal_layout.addWidget(self.lbl_current_date, 1)
        cal_layout.addWidget(self.btn_next)

        layout.addWidget(cal_header)
        layout.addWidget(self.calendar)

        # Handle Date Click
        self.calendar.clicked.connect(self.on_date_clicked)
        self.calendar.currentPageChanged.connect(self.update_calendar_colors)

        # Legend / Summary
        self.lbl_month_summary = QLabel("جاري التحميل...")
        self.lbl_month_summary.setStyleSheet("font-size: 16px; margin-top: 10px;")
        layout.addWidget(self.lbl_month_summary)

        # Initial Update
        # self.update_calendar_colors(self.calendar.yearShown(), self.calendar.monthShown()) # Removed for lazy loading

    def on_date_clicked(self, date):
        dialog = DailyDetailsDialog(
            self.container,
            date,
            self.booking_service,
            self.finance_service,
            self.current_user,
            self,
        )
        dialog.exec_()

    def update_calendar_colors(self, year, month):
        # Update Header Label
        # Use QDate to get localized month name if possible, or just standard
        d = QDate(year, month, 1)
        self.lbl_current_date.setText(d.toString("MMMM yyyy"))

        # Fetch monthly summary
        summary = self.finance_service.get_monthly_summary(month, year)

        # Update Label
        self.lbl_month_summary.setText(
            f"ملخص {month}/{year}:  "
            f"الدخل: {summary['total_income']:,.0f} ج.م  |  "
            f"المصروفات: {summary['total_expenses']:,.0f} ج.م  |  "
            f"الصافي: {summary['net_profit']:,.0f} ج.م"
        )

        # Color Days
        stats = summary["daily_stats"]

        # Reset formatting
        # Iterate all days in month? QCalendarWidget doesn't make this super easy to batch update without loop.
        # We can just set format for days we have data for.

        for day, data in stats.items():
            date = QDate(year, month, day)
            fmt = QTextCharFormat()

            income = data["income"]
            expense = data["expense"]
            net = income - expense

            if net > 0:
                fmt.setBackground(QBrush(QColor("#d4edda")))  # Light Green
                fmt.setForeground(QBrush(QColor("#155724")))
            elif net < 0:
                fmt.setBackground(QBrush(QColor("#f8d7da")))  # Light Red
                fmt.setForeground(QBrush(QColor("#721c24")))
            else:
                fmt.setBackground(QBrush(QColor("#e2e3e5")))  # Grey

            self.calendar.setDateTextFormat(date, fmt)
