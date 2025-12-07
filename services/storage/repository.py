import json
import os
from pathlib import Path
from typing import Any, Optional
from .interfaces import IStorageRepository
from utils.path_helpers import PathHelper
from utils.logger import setup_logger


class FileSystemRepository(IStorageRepository):
    """
    Concrete implementation of IStorageRepository for local file system.
    Handles JSON serialization and atomic writes.
    """

    def __init__(self):
        self.base_path = PathHelper.get_app_data_dir()
        self.logger = setup_logger("FileSystemRepository")

    def _get_full_path(self, category: str, filename: str) -> Path:
        """Resolves the full path for a file."""
        return self.base_path / category / filename

    def save(self, category: str, filename: str, data: Any) -> bool:
        """
        Saves data to a JSON file with atomic write (write to temp then rename).
        """
        try:
            full_path = self._get_full_path(category, filename)
            PathHelper.ensure_dir_exists(full_path.parent)

            # Atomic write: write to a temp file first
            temp_path = full_path.with_suffix(full_path.suffix + ".tmp")

            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)

            # Rename temp file to actual file (atomic operation on most OSs)
            if temp_path.exists():
                # On Windows, replace might fail if destination exists, so we use replace
                temp_path.replace(full_path)

            self.logger.info(f"Successfully saved {filename} to {category}")
            return True

        except Exception as e:
            self.logger.error(f"Failed to save {filename} to {category}: {str(e)}")
            # Clean up temp file if it exists
            if "temp_path" in locals() and temp_path.exists():
                try:
                    os.remove(temp_path)
                except:
                    pass
            return False

    def load(self, category: str, filename: str, quiet: bool = False) -> Optional[Any]:
        """Loads data from a JSON file."""
        try:
            full_path = self._get_full_path(category, filename)

            if not full_path.exists():
                if not quiet:
                    self.logger.warning(f"File not found: {full_path}")
                return None

            with open(full_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            return data

        except json.JSONDecodeError as e:
            self.logger.error(f"Corrupted JSON in {filename}: {str(e)}")
            return None
        except Exception as e:
            self.logger.error(f"Failed to load {filename} from {category}: {str(e)}")
            return None

    def delete(self, category: str, filename: str) -> bool:
        """Deletes a file."""
        try:
            full_path = self._get_full_path(category, filename)
            if full_path.exists():
                os.remove(full_path)
                self.logger.info(f"Deleted {filename} from {category}")
                return True
            return False
        except Exception as e:
            self.logger.error(f"Failed to delete {filename}: {str(e)}")
            return False
