import json
import os
from PyQt5.QtCore import QStandardPaths


class CropPresetRepository:
    """
    Repository for managing crop presets.
    Stores presets in a JSON file in the user's data directory.
    """

    def __init__(self):
        self.data_dir = os.path.join(
            QStandardPaths.writableLocation(QStandardPaths.AppDataLocation),
            "ZoomManager",
            "Settings",
        )
        self.file_path = os.path.join(self.data_dir, "crop_presets.json")
        self._ensure_file()

    def _ensure_file(self):
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
        if not os.path.exists(self.file_path):
            # Default Presets
            defaults = [
                {"name": "1:1 (مربع)", "ratio": 1.0},
                {"name": "4:3 (قياسي)", "ratio": 1.333},
                {"name": "16:9 (عريض)", "ratio": 1.777},
                {"name": "3:4 (شخصية)", "ratio": 0.75},
                {"name": "4:6 (بطاقة)", "ratio": 0.666},
            ]
            self.save_all(defaults)

    def get_all(self):
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading presets: {e}")
            return []

    def save_all(self, presets):
        try:
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(presets, f, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            print(f"Error saving presets: {e}")
            return False

    def add_preset(self, name, ratio):
        presets = self.get_all()
        presets.append({"name": name, "ratio": ratio})
        return self.save_all(presets)
