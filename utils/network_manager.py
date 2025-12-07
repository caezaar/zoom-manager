import socket
import json
from PyQt5.QtCore import QThread, pyqtSignal

PORT = 5555
BUFFER_SIZE = 4096


class NotificationServer(QThread):
    """
    Background thread that listens for incoming network notifications.
    """

    new_request = pyqtSignal(dict)
    error_occurred = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.running = True
        self.server_socket = None

    def run(self):
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            # Allow reuse of address to avoid "Address already in use" errors on quick restarts
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind(("0.0.0.0", PORT))
            self.server_socket.listen(5)
            print(f"Notification Server listening on port {PORT}...")

            while self.running:
                try:
                    # Accept connection with a timeout to allow checking self.running
                    self.server_socket.settimeout(1.0)
                    client_socket, addr = self.server_socket.accept()

                    # Handle client in the same thread for simplicity (short messages)
                    # For heavy loads, we would spawn a new thread per client.
                    self.handle_client(client_socket, addr)

                except socket.timeout:
                    continue  # Just loop back to check self.running
                except Exception as e:
                    if self.running:
                        print(f"Server Accept Error: {e}")
                        self.error_occurred.emit(str(e))

        except Exception as e:
            print(f"Server Startup Error: {e}")
            self.error_occurred.emit(str(e))
        finally:
            self.stop()

    def handle_client(self, client_socket, addr):
        try:
            data = client_socket.recv(BUFFER_SIZE)
            if data:
                try:
                    message = json.loads(data.decode("utf-8"))
                    print(f"Received message from {addr}: {message}")
                    self.new_request.emit(message)

                    # Send Ack
                    response = {"status": "ok", "message": "received"}
                    client_socket.sendall(json.dumps(response).encode("utf-8"))
                except json.JSONDecodeError:
                    print(f"Invalid JSON from {addr}")
        except Exception as e:
            print(f"Error handling client {addr}: {e}")
        finally:
            client_socket.close()

    def stop(self):
        self.running = False
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
        self.quit()
        self.wait()


class NotificationClient:
    """
    Utility to send notifications to a remote server.
    """

    @staticmethod
    def send_request(target_ip, message_dict, timeout=3):
        """
        Sends a JSON message to the target IP.
        Returns (success, response_or_error).
        """
        if not target_ip:
            return False, "Target IP is not set."

        try:
            client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client_socket.settimeout(timeout)
            client_socket.connect((target_ip, PORT))

            # Send Data
            data_str = json.dumps(message_dict)
            client_socket.sendall(data_str.encode("utf-8"))

            # Wait for Ack
            response_data = client_socket.recv(BUFFER_SIZE)
            response = json.loads(response_data.decode("utf-8"))

            client_socket.close()
            return True, response

        except socket.timeout:
            return False, "Connection timed out. Is the designer's app open?"
        except ConnectionRefusedError:
            return False, "Connection refused. Check IP or Firewall."
        except Exception as e:
            return False, str(e)
