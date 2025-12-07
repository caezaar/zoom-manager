from PyQt5.QtWidgets import QLabel
from PyQt5.QtCore import Qt
from .modern_dialog import ModernDialog
from ..styles import COLORS


class ConfirmationDialog(ModernDialog):
    def __init__(self, title, message, parent=None):
        super().__init__(title, parent, width=400, height=200)

        lbl_msg = QLabel(message)
        lbl_msg.setWordWrap(True)
        lbl_msg.setAlignment(Qt.AlignCenter)
        lbl_msg.setStyleSheet(
            f"font-size: 16px; color: {COLORS['text']}; margin: 20px;"
        )
        self.body_layout.addWidget(lbl_msg)

        self.add_footer_buttons("نعم", self.accept)

        # Customize cancel button text if needed, but default "إلغاء" is fine.
