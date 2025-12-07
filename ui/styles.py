from PyQt5.QtGui import QFont, QColor
from qfluentwidgets import setTheme, Theme

# Initialize Fluent Theme
setTheme(Theme.LIGHT)

COLORS = {
    "primary": "#0078d4", # Fluent Blue
    "secondary": "#f3f3f3",
    "accent": "#005a9e",
    "background": "#ffffff",
    "surface": "#ffffff",
    "panel": "#ffffff",
    "text": "#201f1e",
    "text_light": "#605e5c",
    "success": "#107c10",
    "warning": "#d83b01",
    "danger": "#a80000",
    "border": "#edebe9",
    "primary_hover": "#106ebe",
    "danger_hover": "#a80000",
}

FONT_FAMILY = "Segoe UI"

def load_stylesheet():
    return f"""
        * {{
            font-family: '{FONT_FAMILY}';
        }}
    """
