from PyQt5.QtWidgets import (
    QLabel,
    QComboBox,
    QCheckBox,
    QTabWidget,
    QWidget,
    QVBoxLayout,
    QListWidget,
    QListWidgetItem,
)
from PyQt5.QtCore import Qt
from .modern_dialog import ModernDialog
from ..styles import COLORS


class AddServiceDialog(ModernDialog):
    def __init__(self, categories, gift_service, parent=None):
        super().__init__("إضافة خدمة جديدة", parent, height=550, width=500)
        self.categories = categories
        self.gift_service = gift_service

        # Output Data
        self.name_text = ""
        self.price_val = 0.0
        self.selected_category_id = None
        self.allow_instant = False
        self.instant_price = 0.0
        self.allow_by_name = False
        self.by_name_price = 0.0
        self.selected_gift_ids = []

        self.tabs = QTabWidget()
        self.tabs.setStyleSheet(
            f"""
            QTabWidget::pane {{ border: 1px solid {COLORS['border']}; border-radius: 8px; background: white; }}
            QTabBar::tab {{
                background: #f1f1f1; color: {COLORS['text']}; padding: 8px 15px;
                border-top-left-radius: 8px; border-top-right-radius: 8px; margin-right: 2px;
            }}
            QTabBar::tab:selected {{ background: {COLORS['primary']}; color: white; }}
        """
        )

        self.setup_basic_tab()
        self.setup_options_tab()
        self.setup_gifts_tab()

        self.body_layout.addWidget(self.tabs)
        self.add_footer_buttons("حفظ الخدمة", self.save_data)

    def setup_basic_tab(self):
        self.tab_basic = QWidget()
        l = QVBoxLayout(self.tab_basic)

        c1, self.inp_name = self.create_input("اسم الخدمة", "fa5s.concierge-bell")
        c2, self.inp_price = self.create_input("السعر", "fa5s.tag", is_number=True)

        # Category Combo
        self.combo_cat = QComboBox()
        self.combo_cat.setStyleSheet(
            "padding: 10px; border: 1px solid #ddd; border-radius: 8px; background: #f9f9f9;"
        )
        self.combo_cat.addItem("--- اختر الفئة ---", None)
        for cat in self.categories:
            self.combo_cat.addItem(cat.name, cat.id)

        l.addWidget(QLabel("الفئة:"))
        l.addWidget(self.combo_cat)

        l.addWidget(QLabel("اسم الخدمة:"))
        l.addWidget(c1)

        l.addWidget(QLabel("السعر:"))
        l.addWidget(c2)
        l.addStretch()

        self.tabs.addTab(self.tab_basic, "بيانات أساسية")

    def setup_options_tab(self):
        self.tab_options = QWidget()
        l = QVBoxLayout(self.tab_options)

        # Instant Delivery
        self.chk_instant = QCheckBox("تفعيل 'تسليم فوري'")
        l.addWidget(self.chk_instant)

        c_inst, self.inp_instant_price = self.create_input(
            "سعر الزيادة للفوري", "fa5s.bolt", is_number=True
        )
        l.addWidget(QLabel("سعر الزيادة:"))
        l.addWidget(c_inst)

        l.addSpacing(20)

        # By Name
        self.chk_by_name = QCheckBox("تفعيل 'بالاسم'")
        l.addWidget(self.chk_by_name)

        c_name, self.inp_by_name_price = self.create_input(
            "سعر الزيادة للاسم", "fa5s.signature", is_number=True
        )
        l.addWidget(QLabel("سعر الزيادة:"))
        l.addWidget(c_name)

        l.addStretch()
        self.tabs.addTab(self.tab_options, "خيارات إضافية")

    def setup_gifts_tab(self):
        self.tab_gifts = QWidget()
        l = QVBoxLayout(self.tab_gifts)

        l.addWidget(QLabel("حدد الهدايا المرفقة مع هذه الخدمة:"))

        self.list_gifts = QListWidget()
        self.list_gifts.setStyleSheet(
            "border: 1px solid #ddd; border-radius: 8px; padding: 5px;"
        )

        gifts_grouped = self.gift_service.get_all_gifts_grouped()

        for cat_name, items in gifts_grouped.items():
            # Category Header (Disabled item acting as header)
            header = QListWidgetItem(f"--- {cat_name} ---")
            header.setFlags(Qt.NoItemFlags)
            header.setTextAlignment(Qt.AlignCenter)
            self.list_gifts.addItem(header)

            for item in items:
                li = QListWidgetItem(item.name)
                li.setData(Qt.UserRole, item.id)
                li.setFlags(li.flags() | Qt.ItemIsUserCheckable)
                li.setCheckState(Qt.Unchecked)
                self.list_gifts.addItem(li)

        l.addWidget(self.list_gifts)
        self.tabs.addTab(self.tab_gifts, "الهدايا")

    def save_data(self):
        if not self.inp_name.text():
            self.show_toast("تنبيه", "يرجى إدخال اسم الخدمة", "WARNING")
            return

        idx = self.combo_cat.currentIndex()
        if idx <= 0:
            self.show_toast("تنبيه", "يرجى اختيار الفئة", "WARNING")
            return

        self.name_text = self.inp_name.text()
        self.price_val = self.inp_price.value()
        self.selected_category_id = self.combo_cat.itemData(idx)

        # Options
        self.allow_instant = self.chk_instant.isChecked()
        self.instant_price = self.inp_instant_price.value()
        self.allow_by_name = self.chk_by_name.isChecked()
        self.by_name_price = self.inp_by_name_price.value()

        # Gifts
        self.selected_gift_ids = []
        for i in range(self.list_gifts.count()):
            item = self.list_gifts.item(i)
            if item.checkState() == Qt.Checked:
                self.selected_gift_ids.append(item.data(Qt.UserRole))

        self.accept()

    def show_toast(self, title, message, type="INFO"):
        from ..components.toast import ToastNotification

        color = (
            COLORS["success"]
            if type == "SUCCESS"
            else COLORS["danger"] if type == "ERROR" else COLORS["warning"]
        )
        ToastNotification(self, title, message, color).show_toast()
