import os


class Config:
    # Database
    DB_NAME = "studio.db"
    DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), DB_NAME)
    DATABASE_URL = f"sqlite:///{DB_PATH}"

    # App Info
    APP_NAME = "STUDIO PRO"
    APP_VERSION = "2.0.0"

    # Colors
    COLORS = {
        "primary": "#0078d7",
        "primary_hover": "#005a9e",
        "background": "#f4f6f9",
        "panel": "#ffffff",
        "text": "#333333",
        "text_light": "#777777",
        "border": "#c0c5d0",
        "danger": "#dc3545",
        "success": "#28a745",
    }

    # Print Settings
    STUDIO_NAME = "STUDIO PRO"
    STUDIO_SUBTITLE = "للتصوير وتجهيز الحفلات"
    STUDIO_PHONE = "010xxxxxxxxx"


# Global Aliases for easier imports
APP_NAME = Config.APP_NAME
APP_SUBTITLE = Config.STUDIO_SUBTITLE
PHONE = Config.STUDIO_PHONE
COLORS = Config.COLORS
DATABASE_URL = Config.DATABASE_URL
