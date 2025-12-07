from PyQt5.QtWidgets import (
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QWidget,
    QFrame,
)
from .modern_dialog import ModernDialog
from ..components.modern import ModernDoubleSpinBox, ModernCheckBox


class AddCategoryDialog(ModernDialog):
    def __init__(self, parent=None, category=None):
        self.category = category
        title = "إضافة فئة جديدة" if not category else "تعديل الفئة"
        super().__init__(title, parent, width=550, height=600)

        self.init_ui()

    def init_ui(self):
        # Name Input
        self.name_container, self.inp_name = self.create_input(
            "اسم الفئة (مثلاً: زفاف، فيديو)", "fa5s.layer-group"
        )
        self.body_layout.addWidget(QLabel("اسم الفئة:"))
        self.body_layout.addWidget(self.name_container)

        if self.category:
            self.inp_name.setText(self.category.name)

        # Options Container
        opts_container = QWidget()
        opts_layout = QVBoxLayout(opts_container)
        opts_layout.setSpacing(15)
        opts_layout.setContentsMargins(0, 15, 0, 15)

        # 1. Female Photographer & Price
        row_female = QHBoxLayout()
        self.chk_female = ModernCheckBox("إتاحة خاصية تصوير أنسة")
        self.chk_female.toggled.connect(self.toggle_price)
        row_female.addWidget(self.chk_female)

        row_female.addStretch()

        self.lbl_price = QLabel("سعر الخدمة:")
        self.spin_price = ModernDoubleSpinBox()
        self.spin_price.setRange(0, 10000)
        self.spin_price.setSuffix(" ج.م")
        self.spin_price.setEnabled(False)
        self.spin_price.setFixedWidth(120)

        row_female.addWidget(self.lbl_price)
        row_female.addWidget(self.spin_price)

        opts_layout.addLayout(row_female)

        # 2. Show in Bookings Tab
        self.chk_show_tab = ModernCheckBox("إظهار كتبويب رئيسي في الحجوزات")
        self.chk_show_tab.setToolTip("سيظهر تبويب خاص بهذه الفئة في صفحة الحجوزات")
        opts_layout.addWidget(self.chk_show_tab)

        # 3. Wedding Info (Video)
        self.chk_wedding_info = ModernCheckBox("تطلب تفاصيل المناسبة (فيديو)")
        self.chk_wedding_info.setToolTip(
            "سيطلب النظام اسم العريس والعروسة والعنوان ووقت التصوير"
        )
        opts_layout.addWidget(self.chk_wedding_info)

        # 4. Event Date (Photos)
        self.chk_event_date = ModernCheckBox("تطلب تفاصيل المناسبة (صور زفاف)")
        self.chk_event_date.setToolTip("سيطلب النظام تاريخ التصوير فقط")
        opts_layout.addWidget(self.chk_event_date)

        # Separator
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)
        line.setStyleSheet("background-color: #eee; margin: 10px 0;")
        opts_layout.addWidget(line)

        # 5. Featured Cards (Home Page)
        lbl_featured = QLabel("عرض في البطاقات المميزة (الرئيسية):")
        lbl_featured.setStyleSheet("font-weight: bold; margin-bottom: 5px;")
        opts_layout.addWidget(lbl_featured)

        self.chk_wedding_card = ModernCheckBox("عرض في بطاقة 'صور زفاف'")
        opts_layout.addWidget(self.chk_wedding_card)

        self.chk_video_card = ModernCheckBox("عرض في بطاقة 'فيديو'")
        opts_layout.addWidget(self.chk_video_card)

        self.body_layout.addWidget(opts_container)

        # Load Data if Edit
        if self.category:
            self.chk_female.setChecked(self.category.has_female_photographer)
            self.spin_price.setValue(float(self.category.female_photographer_price))
            self.chk_show_tab.setChecked(self.category.show_in_bookings_tab)
            self.chk_wedding_info.setChecked(self.category.requires_wedding_info)
            self.chk_event_date.setChecked(self.category.requires_event_date)
            self.chk_wedding_card.setChecked(self.category.show_in_wedding_card)
            self.chk_video_card.setChecked(self.category.show_in_video_card)
            self.spin_price.setEnabled(self.category.has_female_photographer)

            # Trigger toggle manually to ensure state is correct
            self.toggle_price(self.category.has_female_photographer)

        self.body_layout.addStretch()

        # Footer Buttons
        self.add_footer_buttons(save_text="حفظ", save_callback=self.accept)

    def toggle_price(self, checked):
        self.spin_price.setEnabled(checked)
        if not checked:
            self.spin_price.setValue(0)

    @property
    def category_data(self):
        return {
            "name": self.inp_name.text(),
            "has_female_photographer": self.chk_female.isChecked(),
            "female_photographer_price": self.spin_price.value(),
            "show_in_bookings_tab": self.chk_show_tab.isChecked(),
            "requires_wedding_info": self.chk_wedding_info.isChecked(),
            "requires_event_date": self.chk_event_date.isChecked(),
            "show_in_wedding_card": self.chk_wedding_card.isChecked(),
            "show_in_video_card": self.chk_video_card.isChecked(),
        }
