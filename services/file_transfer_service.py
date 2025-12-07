import os
from .interfaces import IFileTransferService, INetworkProvider


class CombinedFileStream:
    """
    Helper class to treat multiple files as a single continuous stream.
    """

    def __init__(self, paths):
        self.paths = paths
        self.current_file_idx = 0
        self.current_file = None

    def read(self, size):
        if self.current_file is None:
            if self.current_file_idx >= len(self.paths):
                return b""
            try:
                self.current_file = open(self.paths[self.current_file_idx], "rb")
            except Exception:
                # Skip file if error
                self.current_file_idx += 1
                return self.read(size)

        chunk = self.current_file.read(size)
        if not chunk:
            self.current_file.close()
            self.current_file = None
            self.current_file_idx += 1
            return self.read(size)  # Recurse to next file
        return chunk

    def close(self):
        if self.current_file:
            self.current_file.close()


class FileTransferService(IFileTransferService):
    def __init__(self, network_provider: INetworkProvider):
        super().__init__()
        self.network_provider = network_provider

    def send_files(
        self, target_ip: str, file_paths: list, metadata: dict = None
    ) -> bool:
        if not metadata:
            metadata = {}

        files_info = []
        total_size = 0

        valid_paths = []
        for path in file_paths:
            if not os.path.exists(path):
                print(f"Warning: File not found: {path}")
                continue
            size = os.path.getsize(path)
            files_info.append({"name": os.path.basename(path), "size": size})
            total_size += size
            valid_paths.append(path)

        if not valid_paths:
            self.error_occurred.emit("No valid files to send.")
            return False

        metadata.update(
            {"type": "file_transfer", "files": files_info, "payload_size": total_size}
        )

        stream = CombinedFileStream(valid_paths)
        try:
            success, msg = self.network_provider.send(
                target_ip, metadata, payload_source=stream
            )
            if success:
                self.transfer_completed.emit(valid_paths)
                return True
            else:
                self.error_occurred.emit(str(msg))
                return False
        except Exception as e:
            self.error_occurred.emit(str(e))
            return False
        finally:
            stream.close()
