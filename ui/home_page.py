from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QDialog,
    QGridLayout,
    QBoxLayout,
    QScrollArea,
    QFrame,
    QGraphicsDropShadowEffect
)
from PyQt5.QtCore import QTimer, Qt, QThread, pyqtSignal
from PyQt5.QtGui import QColor
from .dialogs import OrderDetailsDialog
from .components.cards import StatCard
from .components.event_card import EventCard
from .components.modern import ModernButton
from .widgets.daily_activity import DailyActivityWidget
from .widgets.recent_bookings_table import RecentBookingsTable
from .dialogs.daily_activity_dialog import DailyActivityDialog
import datetime


from .components.flow_layout import FlowLayout


class DashboardLoader(QThread):
    data_loaded = pyqtSignal(object)

    def __init__(self, container):
        super().__init__()
        self.container = container

    def run(self):
        if not hasattr(self.container, "create_scope"):
            return

        scoped_container = self.container.create_scope()
        try:
            booking_service = scoped_container.booking_service
            finance_service = scoped_container.finance_service
            
            # Fetch Data
            stats = finance_service.get_dashboard_stats()
            featured = booking_service.get_dashboard_featured_events()
            recent_orders = booking_service.get_recent_bookings(limit=5)
            
            today = datetime.date.today()
            activity = booking_service.get_daily_activity(today)

            data = {
                "stats": stats,
                "featured": featured,
                "recent_orders": recent_orders,
                "activity": activity
            }
            self.data_loaded.emit(data)
        except Exception as e:
            print(f"Error in DashboardLoader: {e}")
        finally:
            scoped_container.close()

class HomePage(QWidget):
    def __init__(
        self, booking_service, finance_service, settings_service, current_user, container=None
    ):
        super().__init__()
        self.booking_service = booking_service
        self.finance_service = finance_service
        self.settings_service = settings_service
        self.current_user = current_user
        self.container = container
        self.loader = None
        self.init_ui()

    def init_ui(self):
        # Main Layout (Scroll Area)
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QScrollArea.NoFrame)
        
        # Content Widget
        self.content_widget = QWidget()
        self.content_layout_main = QVBoxLayout(self.content_widget)
        self.content_layout_main.setContentsMargins(20, 20, 20, 20)
        self.content_layout_main.setSpacing(20)

        # 1. Header Section
        top_layout = QHBoxLayout()
        title = QLabel("نظرة عامة")
        title.setObjectName("PageTitle")
        top_layout.addWidget(title)
        top_layout.addStretch()

        # Auto Refresh Timer
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.load_data)
        self.timer.start(30000)  # Refresh every 30 seconds

        # Daily Report Button
        btn_daily = ModernButton(
            " تقرير الخدمات اليومي ",
            icon_name="fa5s.clipboard-list",
            btn_type="primary",
        )
        btn_daily.clicked.connect(self.open_daily_report)
        top_layout.addWidget(btn_daily)

        self.content_layout_main.addLayout(top_layout)

        # 2. Stats Cards Section
        self.cards_container = QWidget()
        self.cards_layout = FlowLayout(self.cards_container, margin=0, h_spacing=15, v_spacing=15)

        self.card_income = StatCard("إيراد اليوم", "0 ج.م", "#28a745")
        self.card_orders = StatCard("حجوزات اليوم", "0", "#0078d7")
        self.card_pending = StatCard("قيد التنفيذ", "0", "#ffc107")
        self.card_staff = StatCard("حضور الموظفين", "0", "#6c757d")

        self.cards_layout.addWidget(self.card_income)
        self.cards_layout.addWidget(self.card_orders)
        self.cards_layout.addWidget(self.card_pending)
        self.cards_layout.addWidget(self.card_staff)

        self.content_layout_main.addWidget(self.cards_container)

        # 3. Main Grid Section (Left: Content, Right: Sidebar)
        # Note: In RTL, Left is actually Right visually if layout direction is set, 
        # but QHBoxLayout adds from Left to Right.
        # We want: [Featured + Table]  [Daily Activity]
        # In RTL:  [Daily Activity]  [Featured + Table] ?
        # Let's stick to logical structure:
        # Main Content (70%) | Sidebar (30%)
        
        self.grid_layout = QHBoxLayout()
        self.grid_layout.setSpacing(20)

        # --- Left Column (Main Content) ---
        self.left_column = QVBoxLayout()
        self.left_column.setSpacing(20)

        # A. Featured Cards
        self.featured_container = QWidget()
        self.featured_layout = QHBoxLayout(self.featured_container)
        self.featured_layout.setContentsMargins(0, 0, 0, 0)
        self.featured_layout.setSpacing(20)
        
        self.left_column.addWidget(self.featured_container)

        # B. Recent Bookings Table
        self.table_container = QFrame()
        self.table_container.setObjectName("CardFrame")
        self.table_container.setStyleSheet("""
            QFrame#CardFrame {
                background-color: white;
                border-radius: 10px;
                border: 1px solid #e0e0e0;
            }
        """)
        # Add shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 20))
        shadow.setOffset(0, 2)
        self.table_container.setGraphicsEffect(shadow)

        self.table_layout = QVBoxLayout(self.table_container)
        self.table_layout.setContentsMargins(15, 15, 15, 15)
        self.table_layout.setSpacing(10)

        lbl_recent = QLabel("أحدث الحجوزات")
        lbl_recent.setStyleSheet("font-size: 16px; font-weight: bold; color: #333;")
        self.table_layout.addWidget(lbl_recent)

        self.recent_table = RecentBookingsTable()
        self.table_layout.addWidget(self.recent_table)

        self.left_column.addWidget(self.table_container)
        
        # Add stretch to push everything up if needed, but table should expand
        # self.left_column.addStretch()

        # --- Right Column (Sidebar) ---
        self.right_column = QVBoxLayout()
        self.right_column.setSpacing(20)

        # Daily Activity Widget Wrapped
        self.activity_container = QFrame()
        self.activity_container.setObjectName("ActivityFrame")
        self.activity_container.setStyleSheet("""
            QFrame#ActivityFrame {
                background-color: white;
                border-radius: 10px;
                border: 1px solid #e0e0e0;
            }
        """)
        # Add shadow
        shadow_act = QGraphicsDropShadowEffect()
        shadow_act.setBlurRadius(15)
        shadow_act.setColor(QColor(0, 0, 0, 20))
        shadow_act.setOffset(0, 2)
        self.activity_container.setGraphicsEffect(shadow_act)

        self.activity_layout = QVBoxLayout(self.activity_container)
        self.activity_layout.setContentsMargins(0, 0, 0, 0) # Widget has its own margins maybe?
        
        # Header is inside DailyActivityWidget now
        
        self.activity_widget = DailyActivityWidget()
        # Remove internal title if it has one? It seems it has "النشاط اليومي" inside?
        # Let's check DailyActivityWidget implementation if needed. 
        # Assuming it's just the list.
        
        self.activity_widget.order_clicked.connect(self.open_details)
        self.activity_widget.more_clicked.connect(self.open_full_activity)
        
        self.activity_layout.addWidget(self.activity_widget)
        self.activity_layout.addStretch()

        self.right_column.addWidget(self.activity_container)
        self.right_column.addStretch() # Push to top

        # Add columns to grid
        # Main content (Left) gets stretch 2, Sidebar (Right) gets stretch 1
        self.grid_layout.addLayout(self.left_column, 70)
        self.grid_layout.addLayout(self.right_column, 30)

        self.content_layout_main.addLayout(self.grid_layout)

        # Track shown notifications to prevent spam
        self.shown_notifications = set()
        self.content_layout_main.addStretch()

        self.scroll_area.setWidget(self.content_widget)
        main_layout.addWidget(self.scroll_area)

    def resizeEvent(self, event):
        # Responsive Logic
        viewport_width = self.scroll_area.viewport().width() if hasattr(self, 'scroll_area') else self.width()
        
        if viewport_width < 750:
            # Stack vertically
            if self.grid_layout.direction() != QBoxLayout.TopToBottom:
                self.grid_layout.setDirection(QBoxLayout.TopToBottom)
                # Reset stretch factors for natural height in stack mode
                self.grid_layout.setStretch(0, 0)
                self.grid_layout.setStretch(1, 0)
                
        else:
            # Horizontal
            if self.grid_layout.direction() != QBoxLayout.LeftToRight:
                self.grid_layout.setDirection(QBoxLayout.LeftToRight)
                # Restore stretch factors
                self.grid_layout.setStretch(0, 70)
                self.grid_layout.setStretch(1, 30)
                
        super().resizeEvent(event)

    def update_card(self, card, val):
        card.set_value(val)

    def update_visibility(self):
        try:
            # Fetch config using SettingsService
            self.card_income.setVisible(self.settings_service.get_setting("dash_card_income", "true") == "true")
            self.card_orders.setVisible(self.settings_service.get_setting("dash_card_orders", "true") == "true")
            self.card_pending.setVisible(self.settings_service.get_setting("dash_card_pending", "true") == "true")
            self.card_staff.setVisible(self.settings_service.get_setting("dash_card_staff", "true") == "true")
            
        except Exception as e:
            print(f"Error loading dashboard config: {e}")

    def load_data(self):
        # 1. Visibility (Fast, Main Thread)
        self.update_visibility()

        if self.container:
            # Use Background Loader
            if self.loader and self.loader.isRunning():
                return
            
            self.loader = DashboardLoader(self.container)
            self.loader.data_loaded.connect(self.on_data_loaded)
            self.loader.start()
        else:
            # Fallback for synchronous load
            print("WARNING: HomePage running in synchronous mode (No Container)")
            self._load_data_sync()

    def on_data_loaded(self, data):
        # Stats
        stats = data["stats"]
        self.update_card(self.card_income, f"{int(stats['today_income'])} ج.م")
        self.update_card(self.card_orders, str(stats["today_count"]))
        self.update_card(self.card_pending, str(stats["pending_count"]))
        self.update_card(self.card_staff, str(stats["active_staff"]))

        # Featured
        self._update_featured(data["featured"])

        # Recent
        self.recent_table.load_data(data["recent_orders"])

        # Activity
        self.activity_widget.load_data(data["activity"])

    def _load_data_sync(self):
        # Stats
        stats = self.finance_service.get_dashboard_stats()
        self.update_card(self.card_income, f"{int(stats['today_income'])} ج.م")
        self.update_card(self.card_orders, str(stats["today_count"]))
        self.update_card(self.card_pending, str(stats["pending_count"]))
        self.update_card(self.card_staff, str(stats["active_staff"]))

        # Featured
        featured = self.booking_service.get_dashboard_featured_events()
        self._update_featured(featured)

        # Recent
        recent_orders = self.booking_service.get_recent_bookings(limit=5)
        self.recent_table.load_data(recent_orders)

        # Activity
        today = datetime.date.today()
        activity = self.booking_service.get_daily_activity(today)
        self.activity_widget.load_data(activity)

    def _update_featured(self, featured):
        # Clear existing
        while self.featured_layout.count():
            child = self.featured_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        # 1. Wedding Card
        if featured["wedding"]:
            card = EventCard(
                featured["wedding"], style_type="wedding", title="حجز صور الزفاف القادم"
            )
            card.details_clicked.connect(lambda evt: self.open_details(evt.id))
            self.featured_layout.addWidget(card)

        # 2. Video Card
        if featured["video"]:
            card = EventCard(
                featured["video"], style_type="video", title="حجز الفيديو القادم"
            )
            card.details_clicked.connect(lambda evt: self.open_details(evt.id))
            self.featured_layout.addWidget(card)

    def open_details(self, order_id):
        order = self.booking_service.get_order_by_id(order_id)
        if order:
            dialog = OrderDetailsDialog(
                order, self.booking_service, self.finance_service, self.current_user, self
            )
            if dialog.exec_() == QDialog.Accepted:
                self.load_data()

    def open_daily_report(self):
        from .dialogs.daily_counter_dialog import DailyCounterDialog

        today = datetime.date.today()
        dialog = DailyCounterDialog(self.booking_service, today, self)
        dialog.exec_()

    def open_full_activity(self):
        dialog = DailyActivityDialog(self.booking_service, self)
        dialog.exec_()
