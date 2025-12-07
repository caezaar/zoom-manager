from abc import abstractmethod
from typing import Tuple, Dict, Any
from PyQt5.QtCore import QObject, pyqtSignal


class INetworkProvider(QObject):
    """
    Abstract base class for network communication providers.
    Inherits from QObject to support signals if needed in implementations.
    """

    # Signal emitted when data is received: (data_dict)
    data_received = pyqtSignal(dict)
    error_occurred = pyqtSignal(str)

    @abstractmethod
    def send(
        self, target_ip: str, data: Dict[str, Any], payload_source=None
    ) -> Tuple[bool, str]:
        """
        Sends data to the target IP.
        payload_source: Optional file-like object or bytes to send after the JSON data.
        Returns (success, message).
        """
        pass

    @abstractmethod
    def start_listening(self):
        """Starts the listener (server)."""
        pass

    @abstractmethod
    def stop_listening(self):
        """Stops the listener."""
        pass


class INotificationService(QObject):
    """
    Abstract base class for the Notification Service.
    """

    # Signal emitted when a valid business request is received
    request_received = pyqtSignal(dict)

    @abstractmethod
    def send_whatsapp_request(
        self, order_id: int, client_name: str, phone: str
    ) -> Tuple[bool, str]:
        """
        Sends a WhatsApp delivery request to the designer.
        """
        pass

    @abstractmethod
    def start_service(self):
        """Starts the underlying network listener if configured as receiver."""
        pass

    @abstractmethod
    def stop_service(self):
        """Stops the service."""
        pass


class IFileTransferService(QObject):
    """
    Abstract base class for File Transfer Service.
    """

    # Signal emitted when progress updates: (percentage)
    progress_updated = pyqtSignal(int)
    # Signal emitted when transfer completes: (files_list)
    transfer_completed = pyqtSignal(list)
    # Signal emitted on error: (error_message)
    error_occurred = pyqtSignal(str)

    @abstractmethod
    def send_files(
        self, target_ip: str, file_paths: list, metadata: dict = None
    ) -> bool:
        """
        Sends files to the target IP.
        """
        pass


class ITimeService(QObject):
    """
    Abstract base class for Time Service.
    """

    # Signal emitted when time travel mode changes: (is_active, current_time)
    time_travel_toggled = pyqtSignal(bool, object)

    @abstractmethod
    def get_current_time(self):
        """Returns the current application time (real or simulated)."""
        pass

    @abstractmethod
    def set_time_travel_date(self, date):
        """Enables time travel mode and sets the current date."""
        pass

    @abstractmethod
    def disable_time_travel(self):
        """Disables time travel mode and reverts to system time."""
        pass

    @abstractmethod
    def is_time_travel_active(self) -> bool:
        """Returns True if time travel mode is active."""
        pass
