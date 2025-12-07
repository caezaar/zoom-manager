import json
import os
from .interfaces import IConfigRepository

CONFIG_FILE = "receiver_config.json"
DEFAULT_CONFIG = {"port": 5555, "auto_start": False}


class LocalConfigRepository(IConfigRepository):
    def __init__(self):
        self.config = self._load_config()

    def _load_config(self):
        if not os.path.exists(CONFIG_FILE):
            self._save_config(DEFAULT_CONFIG)
            return DEFAULT_CONFIG.copy()

        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return DEFAULT_CONFIG.copy()

    def _save_config(self, config):
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(config, f, indent=4)
        except Exception as e:
            print(f"Error saving config: {e}")

    def get_port(self) -> int:
        return self.config.get("port", 5555)

    def get_auto_start(self) -> bool:
        return self.config.get("auto_start", False)

    def set_auto_start(self, enabled: bool):
        self.config["auto_start"] = enabled
        self._save_config(self.config)
