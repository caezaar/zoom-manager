import socket
import json
import struct
import os
import tempfile
from PyQt5.QtCore import QThread, pyqtSignal
from .interfaces import INetworkProvider

PORT = 5555
BUFFER_SIZE = 4096


class ServerThread(QThread):
    """
    Internal thread for handling incoming socket connections.
    """

    request_received = pyqtSignal(dict)
    error_occurred = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.running = True
        self.server_socket = None

    def run(self):
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind(("0.0.0.0", PORT))
            self.server_socket.listen(5)

            while self.running:
                try:
                    self.server_socket.settimeout(1.0)
                    client_socket, addr = self.server_socket.accept()
                    self.handle_client(client_socket, addr)
                except socket.timeout:
                    continue
                except Exception as e:
                    if self.running:
                        self.error_occurred.emit(str(e))
        except Exception as e:
            self.error_occurred.emit(str(e))
        finally:
            self.close_socket()

    def handle_client(self, client_socket, addr):
        try:
            # 1. Read Header (4 bytes)
            header_data = self._recv_all(client_socket, 4)
            if not header_data:
                return

            msg_len = struct.unpack("!I", header_data)[0]

            # 2. Read Metadata (JSON)
            json_data = self._recv_all(client_socket, msg_len)
            if not json_data:
                return

            message = json.loads(json_data.decode("utf-8"))

            # 3. Check for Payload
            payload_size = message.get("payload_size", 0)
            if payload_size > 0:
                # Stream payload to temp file
                temp_dir = tempfile.gettempdir()
                temp_path = os.path.join(
                    temp_dir, f"znotify_payload_{os.urandom(4).hex()}.tmp"
                )

                with open(temp_path, "wb") as f:
                    remaining = payload_size
                    while remaining > 0:
                        chunk_size = min(BUFFER_SIZE, remaining)
                        chunk = client_socket.recv(chunk_size)
                        if not chunk:
                            break
                        f.write(chunk)
                        remaining -= len(chunk)

                message["__payload_path__"] = temp_path

            # Add Sender IP
            message["__sender_ip__"] = addr[0]

            self.request_received.emit(message)

            # Send Ack
            response = {"status": "ok", "message": "received"}
            response_bytes = json.dumps(response).encode("utf-8")
            # Ack is also framed? Or simple?
            # Let's keep Ack simple for now as per previous implementation,
            # BUT previous implementation expected simple JSON.
            # If we change protocol, we should stick to it.
            # However, the client expects an Ack.
            # Let's send simple JSON for Ack to avoid complexity on simple clients if any.
            # But wait, the client (send method) waits for Ack.
            client_socket.sendall(response_bytes)

        except Exception as e:
            print(f"Client Handle Error: {e}")
        finally:
            client_socket.close()

    def _recv_all(self, sock, n):
        data = b""
        while len(data) < n:
            packet = sock.recv(n - len(data))
            if not packet:
                return None
            data += packet
        return data

    def close_socket(self):
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass

    def stop(self):
        self.running = False
        self.wait()


class SocketNetworkProvider(INetworkProvider):
    """
    Implementation of INetworkProvider using TCP Sockets.
    """

    def __init__(self):
        super().__init__()
        self.server_thread = None

    def send(self, target_ip: str, data: dict, payload_source=None) -> tuple:
        if not target_ip:
            return False, "Target IP is missing."

        try:
            client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client_socket.settimeout(10)  # Increased timeout for large files
            client_socket.connect((target_ip, PORT))

            # Prepare JSON
            data_str = json.dumps(data)
            data_bytes = data_str.encode("utf-8")

            # Send Header
            header = struct.pack("!I", len(data_bytes))
            client_socket.sendall(header)

            # Send JSON
            client_socket.sendall(data_bytes)

            # Send Payload if any
            if payload_source:
                if isinstance(payload_source, bytes):
                    client_socket.sendall(payload_source)
                elif hasattr(payload_source, "read"):
                    while True:
                        chunk = payload_source.read(BUFFER_SIZE)
                        if not chunk:
                            break
                        client_socket.sendall(chunk)

            # Wait for Ack
            # Ack is not framed in this implementation (to keep it simple), just raw JSON
            response_data = client_socket.recv(BUFFER_SIZE)
            if response_data:
                response = json.loads(response_data.decode("utf-8"))
                client_socket.close()
                return True, response
            else:
                client_socket.close()
                return True, {}  # Empty ack

        except socket.timeout:
            return False, "Connection timed out."
        except ConnectionRefusedError:
            return False, "Connection refused."
        except Exception as e:
            return False, str(e)

    def start_listening(self):
        if self.server_thread and self.server_thread.isRunning():
            return

        self.server_thread = ServerThread()
        self.server_thread.request_received.connect(self.data_received.emit)
        self.server_thread.error_occurred.connect(self.error_occurred.emit)
        self.server_thread.start()

    def stop_listening(self):
        if self.server_thread:
            self.server_thread.stop()
            self.server_thread = None
