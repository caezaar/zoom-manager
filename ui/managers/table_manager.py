from PyQt5.QtCore import QSettings
from PyQt5.QtWidgets import QTableWidget


class TableStateManager:
    def __init__(self, table_name):
        self.table_name = table_name
        self.settings = QSettings("ZoomManager", "TableStates")

    def save_state(self, table: QTableWidget):
        """Saves the column widths and visibility of the table."""
        # 1. Widths
        widths = []
        for i in range(table.columnCount()):
            widths.append(str(table.columnWidth(i)))
        self.settings.setValue(f"{self.table_name}_widths", ",".join(widths))

        # 2. Hidden Columns
        hidden = []
        for i in range(table.columnCount()):
            if table.isColumnHidden(i):
                hidden.append(str(i))
        self.settings.setValue(f"{self.table_name}_hidden", ",".join(hidden))

    def restore_state(self, table: QTableWidget):
        """Restores the column widths and visibility of the table."""
        # 1. Widths
        widths_str = self.settings.value(f"{self.table_name}_widths")
        if widths_str:
            widths = widths_str.split(",")
            for i, w in enumerate(widths):
                if i < table.columnCount():
                    try:
                        width = int(w)
                        if width > 0:
                            table.setColumnWidth(i, width)
                    except ValueError:
                        pass

        # 2. Hidden Columns
        hidden_str = self.settings.value(f"{self.table_name}_hidden")
        if (
            hidden_str is not None
        ):  # Check for None because empty string means no hidden columns
            hidden_indices = set()
            if hidden_str:
                try:
                    hidden_indices = {int(x) for x in hidden_str.split(",")}
                except ValueError:
                    pass

            for i in range(table.columnCount()):
                if i in hidden_indices:
                    table.setColumnHidden(i, True)
                else:
                    table.setColumnHidden(i, False)

    def connect(self, table: QTableWidget):
        """Connects the table's header resize signal to save state."""
        header = table.horizontalHeader()
        header.sectionResized.connect(lambda: self.save_state(table))
        # Also save when column is hidden/shown?
        # QHeaderView doesn't have a direct signal for visibility change easily accessible without subclassing or event filter.
        # But we can assume save is triggered on resize or manually.
        # For now, we rely on resize or manual save.
        # Ideally, we should also save on close, but that requires reference to parent.

        # Initial restore
        self.restore_state(table)
