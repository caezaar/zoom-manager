import json
from abc import ABC, abstractmethod
from PyQt5.QtWidgets import QTableWidget, QHeaderView

from services.storage.service import StorageService


class IPersistenceProvider(ABC):
    @abstractmethod
    def get_value(self, key, default=None):
        pass

    @abstractmethod
    def set_value(self, key, value):
        pass


from utils.logger import setup_logger


class StoragePersistence(IPersistenceProvider):
    """Persistence provider using the new StorageService (AppData)."""

    def __init__(self):
        self.storage = StorageService()
        self.category = "TableStates"
        self.logger = setup_logger("TableStorage")

    def get_value(self, key, default=None):
        # Load the specific table file: {key}.json
        data = self.storage.load_custom_data(self.category, f"{key}.json", quiet=True)
        if data:
            self.logger.info(f"Loaded state for {key}")
            return json.dumps(data)
        return default

    def set_value(self, key, value):
        # Value comes in as a JSON string from TableStateService,
        # but StorageService expects a dict/list to serialize.
        # So we decode it back to dict to save it as proper JSON file.
        try:
            data = json.loads(value)
            success = self.storage.save_custom_data(self.category, f"{key}.json", data)
            if success:
                self.logger.info(f"Saved state for {key}")
            else:
                self.logger.error(f"Failed to save state for {key}")
        except json.JSONDecodeError:
            self.logger.error(f"Error: Trying to save invalid JSON for table {key}")


class TableStateService:
    def __init__(self, persistence: IPersistenceProvider = None):
        self.persistence = persistence or StoragePersistence()
        self.logger = setup_logger("TableStateService")

    def save_table_state(self, table_id: str, table: QTableWidget):
        """Captures and saves the table state."""
        try:
            state = self.capture_state(table)
            # Serialize to JSON string for robust storage
            json_str = json.dumps(state)
            self.persistence.set_value(table_id, json_str)
        except Exception as e:
            self.logger.error(f"Error saving table state {table_id}: {e}")

    def load_table_state(self, table_id: str, table: QTableWidget):
        """Loads and applies the table state."""
        try:
            json_str = self.persistence.get_value(table_id)
            if not json_str:
                return

            state = json.loads(json_str)
            self.apply_state(table, state)
        except json.JSONDecodeError:
            self.logger.error(f"Error decoding state for table {table_id}")
        except Exception as e:
            self.logger.error(f"Error applying state for table {table_id}: {e}")

    def capture_state(self, table: QTableWidget) -> dict:
        """Extracts state from table widget."""
        widths = {}
        hidden = []

        for i in range(table.columnCount()):
            widths[str(i)] = table.columnWidth(i)
            if table.isColumnHidden(i):
                hidden.append(i)

        return {"version": 1, "widths": widths, "hidden": hidden}

    def apply_state(self, table: QTableWidget, state: dict):
        """Applies state to table widget."""
        self.logger.info(f"Applying state to table: {state}")

        # 1. Widths
        widths = state.get("widths", {})
        for col_idx_str, width in widths.items():
            try:
                col_idx = int(col_idx_str)
                if col_idx < table.columnCount():
                    # Smart Restoration:
                    # Ignore stored width if the column is currently set to Stretch.
                    # This respects the developer's layout intent (Unified System) over the stored user state.
                    header = table.horizontalHeader()
                    current_mode = header.sectionResizeMode(col_idx)
                    self.logger.info(f"Column {col_idx} mode: {current_mode} (Stretch={QHeaderView.Stretch})")
                    
                    if current_mode != QHeaderView.Stretch:
                        table.setColumnWidth(col_idx, int(width))
                        self.logger.info(f"Set column {col_idx} width to {width}")
                    else:
                        self.logger.info(f"Skipped restoring width for Stretch column {col_idx}")
            except ValueError:
                pass

        # 2. Hidden Columns
        if "hidden" in state:
            hidden_indices = set(state["hidden"])
            for i in range(table.columnCount()):
                should_hide = i in hidden_indices
                if table.isColumnHidden(i) != should_hide:
                    table.setColumnHidden(i, should_hide)
                    self.logger.debug(f"Set column {i} hidden: {should_hide}")
