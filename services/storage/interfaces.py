from abc import ABC, abstractmethod
from typing import Any, Optional


class IStorageRepository(ABC):
    """
    Interface for storage operations.
    Decouples the business logic from the specific storage mechanism (File System, Cloud, etc.).
    """

    @abstractmethod
    def save(self, category: str, filename: str, data: Any) -> bool:
        """
        Saves data to the specified category and filename.

        Args:
            category: The sub-folder or category (e.g., 'Workspace', 'Settings').
            filename: The name of the file (e.g., 'config.json').
            data: The data to save (must be serializable).

        Returns:
            True if successful, False otherwise.
        """
        pass

    @abstractmethod
    def load(self, category: str, filename: str, quiet: bool = False) -> Optional[Any]:
        """
        Loads data from the specified category and filename.

        Args:
            category: The sub-folder or category.
            filename: The name of the file.

        Returns:
            The loaded data, or None if not found or error.
        """
        pass

    @abstractmethod
    def delete(self, category: str, filename: str) -> bool:
        """
        Deletes the specified file.

        Args:
            category: The sub-folder or category.
            filename: The name of the file.

        Returns:
            True if successful, False otherwise.
        """
        pass
