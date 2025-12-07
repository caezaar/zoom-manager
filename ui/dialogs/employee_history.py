from PyQt5.QtWidgets import (
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
)
from .modern_dialog import ModernDialog


class EmployeeHistoryDialog(ModernDialog):
    def __init__(self, emp_name, history, parent=None):
        super().__init__(f"سجل حضور: {emp_name}", parent, width=450, height=550)

        table = QTableWidget()
        table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        table.setColumnCount(2)
        table.setHorizontalHeaderLabels(["التاريخ", "وقت الحضور"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.setStyleSheet("border: none;")

        table.setRowCount(len(history))
        for i, record in enumerate(history):
            table.setItem(i, 0, QTableWidgetItem(record.date.strftime("%Y-%m-%d")))
            t_str = str(record.time)
            if hasattr(record.time, "strftime"):
                t_str = (
                    record.time.strftime("%I:%M %p")
                    .replace("PM", "م")
                    .replace("AM", "ص")
                )
            table.setItem(i, 1, QTableWidgetItem(t_str))

        self.body_layout.addWidget(table)

        self.add_footer_buttons("حسناً", self.accept)
        # Remove cancel button since it's just a view dialog
        # Actually add_footer_buttons adds both. Let's just keep it simple or customize.
        # For now, standard footer is fine.
