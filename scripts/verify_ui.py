
import sys
import os
import traceback

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import QApplication

def verify():
    log_file = "verification_result.txt"
    try:
        from ui.main_window import MainWindow
        
        app = QApplication(sys.argv)
        
        # Dummy user data: (id, name, permissions, avatar_path)
        user_data = (1, "Test User", "all", None)
        
        print("Initializing MainWindow...")
        window = MainWindow(user_data)
        print("MainWindow initialized successfully.")
        
        # window.show() # Skip showing to avoid event loop issues in headless, just init is enough for now
        
        with open(log_file, "w") as f:
            f.write("VERIFICATION_SUCCESS\n")
        print("VERIFICATION_SUCCESS")
        
    except Exception as e:
        error_msg = f"VERIFICATION_FAILED: {e}\n{traceback.format_exc()}"
        print(error_msg)
        with open(log_file, "w") as f:
            f.write(error_msg)

if __name__ == "__main__":
    verify()
