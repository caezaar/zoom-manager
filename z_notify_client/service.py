import os
import tempfile
from .interfaces import IReceiverService, IConfigRepository
from services.interfaces import INetworkProvider


class ReceiverService(IReceiverService):
    def __init__(
        self, config_repo: IConfigRepository, network_provider: INetworkProvider
    ):
        super().__init__()
        self.config = config_repo
        self.provider = network_provider

        # Connect Network Signals
        self.provider.data_received.connect(self._handle_data)
        self.provider.error_occurred.connect(self.error_occurred.emit)

    def start(self):
        # We assume the provider uses the default port or we could pass it if the provider supported dynamic ports
        # For now, SocketNetworkProvider uses a constant PORT=5555.
        # In a future refactor, we should pass the port to start_listening.
        self.provider.start_listening()

    def stop(self):
        self.provider.stop_listening()

    def _handle_data(self, data: dict):
        req_type = data.get("type")

        if req_type == "whatsapp_request":
            payload = data.get("data", {})
            self.whatsapp_request_received.emit(payload)
        elif req_type == "notification":
            payload = data.get("data", {})
            self.notification_received.emit(
                payload.get("title", "تنبيه"),
                payload.get("message", ""),
                payload.get("level", "INFO"),
            )
        elif req_type == "file_transfer":
            self._handle_file_transfer(data)

    def _handle_file_transfer(self, data: dict):
        payload_path = data.get("__payload_path__")
        files_info = data.get("files", [])

        if not payload_path or not os.path.exists(payload_path):
            self.error_occurred.emit("File transfer failed: Payload missing.")
            return

        try:
            # Create a temp directory for this batch
            batch_id = os.urandom(4).hex()
            target_dir = os.path.join(
                tempfile.gettempdir(), "ZNotify", f"batch_{batch_id}"
            )
            os.makedirs(target_dir, exist_ok=True)

            received_files = []

            with open(payload_path, "rb") as payload_file:
                for file_info in files_info:
                    name = file_info.get("name")
                    size = file_info.get("size")

                    # Sanitize filename to prevent directory traversal
                    name = os.path.basename(name)
                    target_path = os.path.join(target_dir, name)

                    with open(target_path, "wb") as target_file:
                        remaining = size
                        while remaining > 0:
                            chunk_size = min(4096, remaining)
                            chunk = payload_file.read(chunk_size)
                            if not chunk:
                                break
                            target_file.write(chunk)
                            remaining -= len(chunk)

                    received_files.append(target_path)

            # Clean up payload
            try:
                os.remove(payload_path)
            except:
                pass

            self.files_received.emit(received_files, data)

        except Exception as e:
            self.error_occurred.emit(f"File processing error: {e}")
