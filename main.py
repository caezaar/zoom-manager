import sys
from PyQt5.QtWidgets import QApplication, QDialog
from PyQt5.QtGui import QFont

from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)

    # --- Branding Setup ---
    import ctypes

    myappid = "zoomstudio.zmanager.v2"  # Updated for new version
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)

    from PyQt5.QtGui import QIcon

    app.setWindowIcon(QIcon("assets/icon.png"))
    # ----------------------

    from PyQt5.QtCore import Qt
    app.setLayoutDirection(Qt.RightToLeft)
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    # --- Theme Setup ---
    try:
        from qfluentwidgets import setTheme, Theme
        setTheme(Theme.LIGHT)
    except ImportError:
        print("qfluentwidgets not found. Skipping theme.")

    # Ensure Database Tables Exist
    from database.database import engine, Base

    Base.metadata.create_all(bind=engine)

    # --- Splash Screen ---
    from ui.splash_screen_new import ModernSplashScreen

    splash = ModernSplashScreen()
    splash.show()

    # Create a local event loop to wait for splash to finish
    from PyQt5.QtCore import QEventLoop

    loop = QEventLoop()
    splash.finished.connect(loop.quit)
    loop.exec_()
    # ---------------------

    while True:
        # 1. Login
        from ui.login_page_modern import ModernLoginPage

        login = ModernLoginPage()

        if login.exec_() == QDialog.Accepted:
            user_data = login.user_data

            # 2. Main Window
            window = MainWindow(user_data)
            window.show()
            app.exec_()  # Blocking until window closes

            # 3. Check Logout
            if window.logout_requested:
                continue  # Restart loop
            else:
                break  # Exit App
        else:
            break  # Login Cancelled

    sys.exit(0)


if __name__ == "__main__":
    main()
