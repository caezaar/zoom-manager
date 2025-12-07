from PyQt5.QtWidgets import QTableWidget, QHeaderView, QAbstractItemView, QSizePolicy
from PyQt5.QtCore import Qt
from ..styles import COLORS, FONT_FAMILY
from ..services.table_service import TableStateService


class ModernTableWidget(QTableWidget):
    def __init__(self, table_id=None, parent=None):
        super().__init__(parent)
        self.table_id = table_id
        self.state_service = TableStateService() if table_id else None

        self.setup_style()

        # Connect resize signal if ID is present (MOVED to set_columns to avoid overwrite during init)
        # if self.table_id:
        #     self.horizontalHeader().sectionResized.connect(self.on_section_resized)

    def setup_style(self):
        self.setAlternatingRowColors(True)
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.verticalHeader().setVisible(True)
        self.verticalHeader().setSectionResizeMode(QHeaderView.Interactive)
        self.verticalHeader().setDefaultSectionSize(50)  # Standard row height
        self.setLayoutDirection(Qt.RightToLeft)

        # Header Style
        # Header Style
        self.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.horizontalHeader().setStretchLastSection(False)
        self.horizontalHeader().setDefaultSectionSize(120)
        self.horizontalHeader().setFixedHeight(40)

        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        self.setStyleSheet(
            f"""
            QTableWidget {{
                background-color: white;
                alternate-background-color: #f8f9fa;
                gridline-color: #ecf0f1;
                font-family: '{FONT_FAMILY}';
                font-size: 14px;
                border: 1px solid {COLORS['border']};
                border-radius: 5px;
            }}
            QTableWidget::item {{
                padding: 5px;
                border-bottom: 1px solid #ecf0f1;
            }}
            QTableWidget::item:selected {{
                background-color: {COLORS['primary']};
                color: white;
            }}
            QHeaderView::section {{
                background-color: {COLORS['background']};
                color: {COLORS['text']};
                font-weight: bold;
                border: none;
                border-bottom: 2px solid {COLORS['border']};
                padding: 5px;
            }}
        """
        )

    def showEvent(self, event):
        super().showEvent(event)
        # Safety Net: Enforce Stretch on show to prevent layout oddities
        # Only if we haven't set explicit widths that are NOT stretch
        header = self.horizontalHeader()
        for i in range(header.count()):
            if header.sectionResizeMode(i) == QHeaderView.Interactive:
                # If it's interactive, it might have a fixed width set by restore_state
                # or user config. We leave it.
                pass
            elif header.sectionResizeMode(i) == QHeaderView.ResizeToContents:
                 pass
            else:
                # Default case: Enforce Stretch if it was supposed to be Stretch
                # This ensures layout constraints don't squash it
                if header.sectionResizeMode(i) == QHeaderView.Stretch:
                    header.setSectionResizeMode(i, QHeaderView.Stretch)

    def set_columns(self, columns, column_config=None):
        self.setColumnCount(len(columns))
        self.setHorizontalHeaderLabels(columns)

        # Apply config if provided (BEFORE restoring state to set defaults)
        if column_config:
            self.set_column_config(column_config)

        # Restore state if service exists
        if self.state_service and self.table_id:
            print(f"DEBUG: Loading state for table {self.table_id}")
            self.state_service.load_table_state(self.table_id, self)

        # Setup Context Menu for Header
        header = self.horizontalHeader()
        header.setContextMenuPolicy(Qt.CustomContextMenu)
        # Disconnect previous connection if any to avoid duplicates
        try:
            header.customContextMenuRequested.disconnect()
        except TypeError:
            pass
        header.customContextMenuRequested.connect(self.show_header_menu)

        # Connect resize signal NOW (after loading state)
        # This ensures we don't save the default widths over the user's saved widths
        if self.table_id:
            try:
                header.sectionResized.disconnect(self.on_section_resized)
            except TypeError:
                pass
            header.sectionResized.connect(self.on_section_resized)

    def set_column_config(self, config):
        """
        Configures column resizing and widths.
        config: dict where key is column index, and value is either:
            - QHeaderView.ResizeMode (e.g. QHeaderView.Stretch)
            - int (fixed width)
        """
        header = self.horizontalHeader()
        # Disable global stretch last section if we are configuring specific columns
        header.setStretchLastSection(False)

        for col_idx, setting in config.items():
            if isinstance(setting, int):
                # Fixed Width -> Interactive (User can resize, starts at fixed width)
                header.setSectionResizeMode(col_idx, QHeaderView.Interactive)
                self.setColumnWidth(col_idx, setting)
            else:
                # Resize Mode (Stretch, ResizeToContents, etc.)
                header.setSectionResizeMode(col_idx, setting)

    def set_row_config(self, height=50, interactive=False):
        """
        Configures row height and interactivity.
        height: int (default row height)
        interactive: bool (if True, shows vertical header to allow manual resizing)
        """
        header = self.verticalHeader()
        header.setDefaultSectionSize(height)
        header.setVisible(interactive)
        if interactive:
            header.setSectionResizeMode(QHeaderView.Interactive)
        else:
            header.setSectionResizeMode(QHeaderView.Fixed)

    def add_action_buttons(self, row, col, actions):
        """
        Adds a standardized action button container to a cell.
        actions: list of dicts with keys: 'icon', 'color', 'callback', 'tooltip' (optional)
        """
        from PyQt5.QtWidgets import QWidget, QHBoxLayout, QPushButton
        import qtawesome as qta

        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(8)
        layout.setAlignment(Qt.AlignCenter)

        for action in actions:
            btn = QPushButton()
            btn.setIcon(qta.icon(action["icon"], color=action["color"]))
            btn.setFlat(True)
            btn.setCursor(Qt.PointingHandCursor)
            if "tooltip" in action:
                btn.setToolTip(action["tooltip"])

            btn.clicked.connect(action["callback"])
            layout.addWidget(btn)

        self.setCellWidget(row, col, container)

    def show_header_menu(self, pos):
        from PyQt5.QtWidgets import QMenu, QAction

        header = self.horizontalHeader()
        menu = QMenu(self)

        for i in range(self.columnCount()):
            col_name = self.horizontalHeaderItem(i).text()
            action = QAction(col_name, menu)
            action.setCheckable(True)
            action.setChecked(not self.isColumnHidden(i))
            action.setData(i)
            action.triggered.connect(
                lambda checked, col=i: self.toggle_column(col, checked)
            )
            menu.addAction(action)

        menu.exec_(header.mapToGlobal(pos))

    def toggle_column(self, col_index, checked):
        self.setColumnHidden(col_index, not checked)
        if self.state_service and self.table_id:
            self.state_service.save_table_state(self.table_id, self)

    def on_section_resized(self, logicalIndex, oldSize, newSize):
        if self.state_service and self.table_id:
            self.state_service.save_table_state(self.table_id, self)
