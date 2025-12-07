from .interfaces import INotificationService, INetworkProvider
from database.repositories import SettingsRepository


class NotificationService(INotificationService):
    """
    Business Logic Service for handling Notifications.
    Decouples UI from Network Provider.
    """

    def __init__(
        self, network_provider: INetworkProvider, settings_repo: SettingsRepository
    ):
        super().__init__()
        self.provider = network_provider
        self.settings_repo = settings_repo

        # Connect Provider signals to Service signals
        self.provider.data_received.connect(self._handle_incoming_data)

    def send_whatsapp_request(
        self, order_id: int, client_name: str, phone: str
    ) -> tuple:
        """
        Constructs payload and sends request to Designer.
        """
        target_ip = self.settings_repo.get_setting("designer_ip", "")
        if not target_ip:
            return False, "لم يتم تحديد عنوان IP لجهاز المصمم في الإعدادات."

        payload = {
            "type": "whatsapp_request",
            "data": {"order_id": order_id, "name": client_name, "phone": phone},
        }

        return self.provider.send(target_ip, payload)

    def start_service(self):
        """
        Starts listening if this node is configured as a receiver.
        """
        is_receiver = self.settings_repo.get_setting("is_receiver_node", "False")
        if is_receiver == "True":
            self.provider.start_listening()

    def stop_service(self):
        self.provider.stop_listening()

    def _handle_incoming_data(self, data: dict):
        """
        Validates incoming data and emits business signal.
        """
        req_type = data.get("type")
        if req_type == "whatsapp_request":
            payload = data.get("data", {})
            if "__sender_ip__" in data:
                payload["__sender_ip__"] = data["__sender_ip__"]
            self.request_received.emit(payload)
