from PyQt5.QtWidgets import (
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QListWidget,
    QListWidgetItem,
    QWidget,
    QComboBox,
    QMessageBox,
    QTabWidget,
)
from PyQt5.QtCore import Qt
from .modern_dialog import ModernDialog
from ..styles import COLORS


class GiftManagerDialog(ModernDialog):
    def __init__(self, gift_service, parent=None):
        super().__init__("إدارة الهدايا", parent, width=600, height=500)
        self.gift_service = gift_service

        self.tabs = QTabWidget()
        self.tabs.setStyleSheet(
            f"""
            QTabWidget::pane {{ border: 1px solid {COLORS['border']}; border-radius: 8px; background: white; }}
            QTabBar::tab {{
                background: #f1f1f1; color: {COLORS['text']}; padding: 10px 20px;
                border-top-left-radius: 8px; border-top-right-radius: 8px; margin-right: 2px;
            }}
            QTabBar::tab:selected {{ background: {COLORS['primary']}; color: white; }}
        """
        )

        self.setup_items_tab()
        self.setup_categories_tab()

        self.body_layout.addWidget(self.tabs)

        # We don't need a main save button, actions are immediate
        self.add_footer_buttons("إغلاق", self.accept)
        # Hack: Change save button text/icon to just Close since we don't have a global save
        # Actually, let's just use the close button from footer or header.
        # But add_footer_buttons adds a "Save" and "Cancel".
        # Let's just clear the footer layout and add a Close button.

        # Clear existing footer items
        while self.footer_layout.count():
            item = self.footer_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        btn_close = QPushButton(" إغلاق ")
        btn_close.setStyleSheet(
            """
            QPushButton {
                background-color: #f8f9fa; color: #333; border: 1px solid #ddd;
                border-radius: 8px; padding: 10px 20px; font-weight: bold; font-size: 14px;
            }
            QPushButton:hover { background-color: #e2e6ea; }
        """
        )
        btn_close.clicked.connect(self.accept)
        self.footer_layout.addStretch()
        self.footer_layout.addWidget(btn_close)
        self.footer_layout.addStretch()

    def setup_categories_tab(self):
        self.tab_cats = QWidget()
        l = QVBoxLayout(self.tab_cats)

        # Add Section
        add_layout = QHBoxLayout()
        c, self.inp_cat_name = self.create_input(
            "اسم الفئة الجديدة", "fa5s.layer-group"
        )
        btn_add = QPushButton("إضافة")
        btn_add.setStyleSheet(
            f"background: {COLORS['primary']}; color: white; border-radius: 8px; padding: 8px 15px;"
        )
        btn_add.clicked.connect(self.add_category)

        add_layout.addWidget(c)
        add_layout.addWidget(btn_add)
        l.addLayout(add_layout)

        # List Section
        self.list_cats = QListWidget()
        self.list_cats.setStyleSheet(
            "border: 1px solid #ddd; border-radius: 8px; padding: 5px;"
        )
        l.addWidget(self.list_cats)

        # Delete Button
        btn_del = QPushButton("حذف الفئة المحددة")
        btn_del.setStyleSheet(
            "color: red; border: 1px solid red; border-radius: 8px; padding: 5px;"
        )
        btn_del.clicked.connect(self.delete_category)
        l.addWidget(btn_del)

        self.tabs.addTab(self.tab_cats, "فئات الهدايا")
        self.refresh_categories()

    def setup_items_tab(self):
        self.tab_items = QWidget()
        l = QVBoxLayout(self.tab_items)

        # Filter/Select Category
        l.addWidget(QLabel("اختر الفئة:"))
        self.combo_cat_filter = QComboBox()
        self.combo_cat_filter.setStyleSheet(
            "padding: 8px; border: 1px solid #ddd; border-radius: 8px;"
        )
        self.combo_cat_filter.currentIndexChanged.connect(self.refresh_items)
        l.addWidget(self.combo_cat_filter)

        # Add Item Section
        add_layout = QHBoxLayout()
        c, self.inp_item_name = self.create_input("اسم الهدية الجديدة", "fa5s.gift")
        btn_add = QPushButton("إضافة")
        btn_add.setStyleSheet(
            f"background: {COLORS['primary']}; color: white; border-radius: 8px; padding: 8px 15px;"
        )
        btn_add.clicked.connect(self.add_item)

        add_layout.addWidget(c)
        add_layout.addWidget(btn_add)
        l.addLayout(add_layout)

        # List Section
        self.list_items = QListWidget()
        self.list_items.setStyleSheet(
            "border: 1px solid #ddd; border-radius: 8px; padding: 5px;"
        )
        l.addWidget(self.list_items)

        # Delete Button
        btn_del = QPushButton("حذف الهدية المحددة")
        btn_del.setStyleSheet(
            "color: red; border: 1px solid red; border-radius: 8px; padding: 5px;"
        )
        btn_del.clicked.connect(self.delete_item)
        l.addWidget(btn_del)

        self.tabs.addTab(self.tab_items, "عناصر الهدايا")

    def refresh_categories(self):
        self.list_cats.clear()
        self.combo_cat_filter.clear()

        cats = self.gift_service.get_all_categories()
        for cat in cats:
            # List
            item = QListWidgetItem(cat.name)
            item.setData(Qt.UserRole, cat.id)
            self.list_cats.addItem(item)

            # Combo
            self.combo_cat_filter.addItem(cat.name, cat.id)

        self.refresh_items()

    def refresh_items(self):
        self.list_items.clear()
        idx = self.combo_cat_filter.currentIndex()
        if idx < 0:
            return

        cat_id = self.combo_cat_filter.itemData(idx)
        items = self.gift_service.gift_repo.get_items_by_category(
            cat_id
        )  # Access repo directly or add method to service

        for item in items:
            li = QListWidgetItem(item.name)
            li.setData(Qt.UserRole, item.id)
            self.list_items.addItem(li)

    def add_category(self):
        name = self.inp_cat_name.text().strip()
        if not name:
            return

        success, res = self.gift_service.create_category(name)
        if success:
            self.inp_cat_name.clear()
            self.refresh_categories()
        else:
            QMessageBox.warning(self, "خطأ", str(res))

    def delete_category(self):
        row = self.list_cats.currentRow()
        if row < 0:
            return

        cat_id = self.list_cats.item(row).data(Qt.UserRole)

        confirm = QMessageBox.question(
            self,
            "تأكيد",
            "هل أنت متأكد من حذف هذه الفئة؟ سيتم حذف جميع الهدايا بداخلها.",
            QMessageBox.Yes | QMessageBox.No,
        )
        if confirm == QMessageBox.Yes:
            success = self.gift_service.delete_category(cat_id)
            if success:
                self.refresh_categories()
            else:
                QMessageBox.warning(self, "خطأ", "فشل الحذف. ربما الفئة مرتبطة بخدمات.")

    def add_item(self):
        name = self.inp_item_name.text().strip()
        if not name:
            return

        idx = self.combo_cat_filter.currentIndex()
        if idx < 0:
            QMessageBox.warning(self, "تنبيه", "يرجى اختيار فئة أولاً")
            return

        cat_id = self.combo_cat_filter.itemData(idx)

        success, res = self.gift_service.create_item(cat_id, name)
        if success:
            self.inp_item_name.clear()
            self.refresh_items()
        else:
            QMessageBox.warning(self, "خطأ", str(res))

    def delete_item(self):
        row = self.list_items.currentRow()
        if row < 0:
            return

        item_id = self.list_items.item(row).data(Qt.UserRole)

        confirm = QMessageBox.question(
            self,
            "تأكيد",
            "هل أنت متأكد من حذف هذه الهدية؟",
            QMessageBox.Yes | QMessageBox.No,
        )
        if confirm == QMessageBox.Yes:
            success = self.gift_service.delete_item(item_id)
            if success:
                self.refresh_items()
            else:
                QMessageBox.warning(self, "خطأ", "فشل الحذف.")
