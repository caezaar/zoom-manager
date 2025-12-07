from PyQt5.QtWidgets import QWidget, QHBoxLayout, QLabel, QFrame
from PyQt5.QtCore import pyqtSignal, QDate
from .modern import ModernLineEdit, ModernDateEdit, ModernButton


class UnifiedFilterWidget(QWidget):
    """
    A reusable widget for unified search and filtering.
    Features:
    - Search Text (Client Name, Phone, ID, etc.)
    - Date Range (From - To)
    - Apply Button
    """

    # Signal emitted when filter changes or apply is clicked
    # Returns a dict: {'query': str, 'start_date': date|None, 'end_date': date|None}
    filter_changed = pyqtSignal(dict)

    def __init__(self, parent=None, show_date_range=True, show_search=True):
        super().__init__(parent)
        self.show_date_range = show_date_range
        self.show_search = show_search
        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        # Search Input
        if self.show_search:
            self.inp_search = ModernLineEdit(placeholder="بحث (اسم، هاتف، رقم...)")
            self.inp_search.setFixedWidth(250)
            self.inp_search.returnPressed.connect(self.apply_filter)
            layout.addWidget(self.inp_search)

        # Date Range
        if self.show_date_range:
            # Separator
            if self.show_search:
                line = QFrame()
                line.setFrameShape(QFrame.VLine)
                line.setFrameShadow(QFrame.Sunken)
                layout.addWidget(line)

            layout.addWidget(QLabel("من:"))
            self.date_from = ModernDateEdit()
            self.date_from.setDate(QDate.currentDate())
            self.date_from.setFixedWidth(140)
            layout.addWidget(self.date_from)

            layout.addWidget(QLabel("إلى:"))
            self.date_to = ModernDateEdit()
            self.date_to.setDate(QDate.currentDate())
            self.date_to.setFixedWidth(140)
            layout.addWidget(self.date_to)

        # Apply Button
        self.btn_apply = ModernButton(
            " تطبيق ", icon_name="fa5s.filter", btn_type="primary"
        )
        self.btn_apply.clicked.connect(self.apply_filter)
        layout.addWidget(self.btn_apply)

        # Reset Button
        self.btn_reset = ModernButton("", icon_name="fa5s.undo", btn_type="secondary")
        self.btn_reset.setToolTip("إعادة تعيين")
        self.btn_reset.setFixedWidth(40)
        self.btn_reset.clicked.connect(self.reset_filters)
        layout.addWidget(self.btn_reset)

        layout.addStretch()

    def apply_filter(self):
        criteria = {}

        if self.show_search:
            criteria["query"] = self.inp_search.text().strip()

        if self.show_date_range:
            criteria["start_date"] = self.date_from.date().toPyDate()
            criteria["end_date"] = self.date_to.date().toPyDate()

        self.filter_changed.emit(criteria)

    def reset_filters(self):
        if self.show_search:
            self.inp_search.clear()

        if self.show_date_range:
            self.date_from.setDate(QDate.currentDate())
            self.date_to.setDate(QDate.currentDate())

        self.apply_filter()

    def get_criteria(self):
        criteria = {}
        if self.show_search:
            criteria["query"] = self.inp_search.text().strip()
        if self.show_date_range:
            criteria["start_date"] = self.date_from.date().toPyDate()
            criteria["end_date"] = self.date_to.date().toPyDate()
        return criteria
