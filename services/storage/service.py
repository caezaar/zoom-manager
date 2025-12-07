from typing import Any, Optional, Dict
from .interfaces import IStorageRepository
from .repository import FileSystemRepository


class StorageService:
    """
    Business logic layer for storage operations.
    Acts as a facade for the repository and handles high-level logic.
    """

    def __init__(self, repository: Optional[IStorageRepository] = None):
        # Dependency Injection: Allow passing a mock repository, default to FileSystem
        self.repository = repository or FileSystemRepository()

    def save_workspace_config(self, config: Dict[str, Any]) -> bool:
        """Saves workspace configuration."""
        # Add any business validation here if needed
        return self.repository.save("Workspace", "config.json", config)

    def load_workspace_config(self) -> Dict[str, Any]:
        """Loads workspace configuration. Returns empty dict if not found."""
        data = self.repository.load("Workspace", "config.json")
        return data if data is not None else {}

    def save_user_preferences(self, prefs: Dict[str, Any]) -> bool:
        """Saves user preferences."""
        return self.repository.save("Settings", "preferences.json", prefs)

    def load_user_preferences(self) -> Dict[str, Any]:
        """Loads user preferences."""
        data = self.repository.load("Settings", "preferences.json")
        return data if data is not None else {}

    def save_custom_data(self, category: str, filename: str, data: Any) -> bool:
        """Generic save for other needs."""
        return self.repository.save(category, filename, data)

    def load_custom_data(self, category: str, filename: str, quiet: bool = False) -> Optional[Any]:
        """Generic load for other needs."""
        return self.repository.load(category, filename, quiet=quiet)

    def delete_custom_data(self, category: str, filename: str) -> bool:
        """Generic delete for other needs."""
        return self.repository.delete(category, filename)
