from PyQt5.QtWidgets import QShortcut
from PyQt5.QtGui import QKeySequence


class ShortcutManager:
    def __init__(self, window, repo):
        self.window = window
        self.repo = repo
        self.shortcuts = {}  # action -> QShortcut instance
        self.callbacks = {}  # action -> function

    def register_callback(self, action, callback):
        """Registers a function to be called for a specific action."""
        self.callbacks[action] = callback

    def load_and_apply_shortcuts(self):
        """Loads shortcuts from DB and applies them to the window."""
        # 1. Clear existing shortcuts
        for s in self.shortcuts.values():
            s.setEnabled(False)
            s.setParent(None)
        self.shortcuts.clear()

        # 2. Get Shortcuts from DB
        db_shortcuts = self.repo.get_shortcuts()

        # 3. Default Fallbacks
        defaults = {
            "toggle_fullscreen": "F11",
            "save": "Ctrl+S",
            "new_booking": "Ctrl+N",
            "refresh": "F5",
            "close_dialog": "Esc",
            "print": "Ctrl+P",
        }

        # Merge
        final_shortcuts = defaults.copy()
        final_shortcuts.update(db_shortcuts)

        # 4. Create QShortcuts
        for action, key_seq in final_shortcuts.items():
            if action in self.callbacks:
                shortcut = QShortcut(QKeySequence(key_seq), self.window)
                shortcut.activated.connect(self.callbacks[action])
                self.shortcuts[action] = shortcut
                print(f"Shortcut Registered: {action} -> {key_seq}")  # Debug
