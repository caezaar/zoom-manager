from PyQt5.QtCore import QUrl, QMimeData
from PyQt5.QtGui import QDesktopServices, QGuiApplication
from typing import List
import os


class SystemHelper:
    """
    Helper class for System/OS level interactions.
    Encapsulates Clipboard and Browser logic.
    """

    @staticmethod
    def copy_files_to_clipboard(file_paths: List[str]) -> bool:
        """
        Copies a list of file paths to the system clipboard.
        """
        try:
            clipboard = QGuiApplication.clipboard()
            mime_data = QMimeData()

            urls = [QUrl.fromLocalFile(p) for p in file_paths if os.path.exists(p)]
            if not urls:
                return False

            mime_data.setUrls(urls)
            clipboard.setMimeData(mime_data)
            return True
        except Exception as e:
            print(f"Clipboard Error: {e}")
            return False

    @staticmethod
    def open_url(url: str) -> bool:
        """
        Opens a URL in the default system browser.
        """
        try:
            return QDesktopServices.openUrl(QUrl(url))
        except Exception as e:
            print(f"Browser Error: {e}")
            return False

    @staticmethod
    def open_whatsapp(phone: str):
        """
        Opens WhatsApp Web/App for the given phone number.
        Handles formatting.
        """
        clean_phone = phone.strip()
        # Basic formatting for Egypt (Default)
        if clean_phone.startswith("01"):
            clean_phone = "+20" + clean_phone[1:]

        url = f"https://wa.me/{clean_phone}"
        SystemHelper.open_url(url)
