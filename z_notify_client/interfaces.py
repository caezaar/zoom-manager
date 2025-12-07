from abc import ABC, abstractmethod
from PyQt5.QtCore import QObject, pyqtSignal


class IConfigRepository(ABC):
    @abstractmethod
    def get_port(self) -> int:
        pass

    @abstractmethod
    def get_auto_start(self) -> bool:
        pass

    @abstractmethod
    def set_auto_start(self, enabled: bool):
        pass


class IReceiverService(QObject):
    # Signal emitted when a WhatsApp request is received: (data_dict)
    whatsapp_request_received = pyqtSignal(dict)
    # Signal emitted for generic notifications: (title, message, type)
    notification_received = pyqtSignal(str, str, str)
    # Signal emitted when files are received: (list_of_file_paths, metadata_dict)
    files_received = pyqtSignal(list, dict)
    # Signal for errors
    error_occurred = pyqtSignal(str)

    @abstractmethod
    def start(self):
        pass

    @abstractmethod
    def stop(self):
        pass
