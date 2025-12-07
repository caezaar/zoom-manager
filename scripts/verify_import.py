
import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    from ui.main_window import MainWindow
    print("SUCCESS: MainWindow imported successfully.")
except ImportError as e:
    print(f"ERROR: Failed to import MainWindow: {e}")
except Exception as e:
    print(f"ERROR: An unexpected error occurred: {e}")
