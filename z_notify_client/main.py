import sys
import os

# Add parent directory to path to allow importing shared modules
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.abspath(os.path.join(current_dir, ".."))
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

from PyQt5.QtWidgets import QApplication
from z_notify_client.config_repo import LocalConfigRepository
from z_notify_client.service import ReceiverService
from z_notify_client.ui.tray_app import ReceiverTrayApp
from services.network_provider import SocketNetworkProvider


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)  # Important for Tray App

    # Dependency Injection
    config_repo = LocalConfigRepository()
    network_provider = SocketNetworkProvider()
    service = ReceiverService(config_repo, network_provider)

    # Start UI
    tray_app = ReceiverTrayApp(app, service)

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
