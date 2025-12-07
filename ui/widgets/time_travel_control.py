from PyQt5.QtWidgets import QWidget, QHBoxLayout, QLabel
from PyQt5.QtCore import pyqtSignal, QDate, Qt
from qfluentwidgets import DatePicker, SwitchButton, FluentIcon
from datetime import datetime


class TimeTravelControl(QWidget):
    """
    Widget to control Time Travel Mode.
    Contains a toggle switch and a date picker.
    """

    # Signal emitted when mode changes: (is_active, date)
    mode_changed = pyqtSignal(bool, object)

    def __init__(self, time_service, parent=None):
        super().__init__(parent)
        self.time_service = time_service
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(10)

        # Label
        self.label = QLabel("Time Travel:", self)
        
        # Date Picker
        self.date_picker = DatePicker(self)
        self.date_picker.setDate(QDate.currentDate())
        self.date_picker.dateChanged.connect(self._on_date_changed)
        self.date_picker.setEnabled(False)  # Disabled by default until toggled on

        # Toggle Switch
        self.toggle = SwitchButton(parent=self)
        self.toggle.checkedChanged.connect(self._on_toggle)
        self.toggle.setOnText("ON")
        self.toggle.setOffText("OFF")

        self.layout.addWidget(self.label)
        self.layout.addWidget(self.date_picker)
        self.layout.addWidget(self.toggle)

        # Initialize state from service
        self._update_ui_from_service()
        
        # Listen to service changes (in case changed elsewhere)
        self.time_service.time_travel_toggled.connect(self._on_service_update)

    def _on_toggle(self, checked):
        self.date_picker.setEnabled(checked)
        if checked:
            qdate = self.date_picker.date
            py_date = datetime(qdate.year(), qdate.month(), qdate.day()).date()
            self.time_service.set_time_travel_date(py_date)
        else:
            self.time_service.disable_time_travel()

    def _on_date_changed(self, qdate):
        if self.toggle.isChecked():
            py_date = datetime(qdate.year(), qdate.month(), qdate.day()).date()
            self.time_service.set_time_travel_date(py_date)

    def _update_ui_from_service(self):
        is_active = self.time_service.is_time_travel_active()
        self.toggle.setChecked(is_active)
        self.date_picker.setEnabled(is_active)
        
        current_time = self.time_service.get_current_time()
        # If active, current_time is the travel time. If not, it's now.
        # We want the picker to show the travel date if active, or today if not.
        self.date_picker.setDate(QDate(current_time.year, current_time.month, current_time.day))

    def _on_service_update(self, is_active, current_time):
        # Block signals to prevent feedback loop
        self.toggle.blockSignals(True)
        self.date_picker.blockSignals(True)
        
        self.toggle.setChecked(is_active)
        self.date_picker.setEnabled(is_active)
        self.date_picker.setDate(QDate(current_time.year, current_time.month, current_time.day))
        
        self.toggle.blockSignals(False)
        self.date_picker.blockSignals(False)
    def resizeEvent(self, event):
        width = self.width()
        if width < 150:
            self.label.hide()
            self.date_picker.hide()
        elif width < 250:
            self.label.hide()
            self.date_picker.show()
        else:
            self.label.show()
            self.date_picker.show()
        super().resizeEvent(event)
