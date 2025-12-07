from PyQt5.QtWidgets import QLabel
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QKeySequence
from .modern_dialog import ModernDialog
from ..styles import COLORS


class ShortcutDialog(ModernDialog):
    def __init__(self, action_name, current_key, parent=None):
        super().__init__(f"تغيير اختصار: {action_name}", parent, height=300)
        self.action_name = action_name
        self.recorded_key = current_key

        self.lbl_instruction = QLabel("اضغط على المفاتيح التي تريد تسجيلها...")
        self.lbl_instruction.setAlignment(Qt.AlignCenter)
        self.lbl_instruction.setStyleSheet("color: #7f8c8d; font-size: 14px;")
        self.body_layout.addWidget(self.lbl_instruction)

        self.lbl_key = QLabel(current_key if current_key else "None")
        self.lbl_key.setAlignment(Qt.AlignCenter)
        self.lbl_key.setStyleSheet(
            f"font-size: 24px; font-weight: bold; color: {COLORS['primary']}; border: 2px dashed {COLORS['border']}; padding: 20px; border-radius: 10px; background: #f9f9f9;"
        )
        self.body_layout.addWidget(self.lbl_key)

        self.body_layout.addStretch()

        # Footer
        self.add_footer_buttons("حفظ", self.accept)

        # Focus for key events
        self.setFocusPolicy(Qt.StrongFocus)

    def keyPressEvent(self, event):
        key = event.key()
        modifiers = event.modifiers()

        # Ignore standalone modifiers
        if key in (Qt.Key_Control, Qt.Key_Shift, Qt.Key_Alt, Qt.Key_Meta):
            return

        # Build key string
        sequence = []
        if modifiers & Qt.ControlModifier:
            sequence.append("Ctrl")
        if modifiers & Qt.ShiftModifier:
            sequence.append("Shift")
        if modifiers & Qt.AltModifier:
            sequence.append("Alt")

        # Get key text
        key_text = QKeySequence(key).toString()
        if key_text:
            sequence.append(key_text)

        final_key = "+".join(sequence)
        self.recorded_key = final_key
        self.lbl_key.setText(final_key)
        self.lbl_instruction.setText("تم التسجيل! اضغط حفظ للتأكيد.")
