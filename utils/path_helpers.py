import os
import sys
from pathlib import Path


class PathHelper:
    """Helper class for resolving system paths."""

    APP_NAME = "ZoomManager"

    @staticmethod
    def get_app_data_dir() -> Path:
        """
        Returns the application data directory.
        On Windows: %APPDATA%/ZoomManager
        On others: ~/.zoommanager
        """
        if sys.platform == "win32":
            base_path = Path(os.getenv("APPDATA"))
        else:
            # Use XDG standard: ~/.local/share/ZoomManager
            base_path = Path.home() / ".local" / "share"

        app_data_path = base_path / PathHelper.APP_NAME
        return app_data_path

    @staticmethod
    def ensure_dir_exists(path: Path) -> None:
        """Ensures that the directory exists, creating it if necessary."""
        path.mkdir(parents=True, exist_ok=True)
