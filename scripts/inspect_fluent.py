
import sys
from PyQt5.QtWidgets import QApplication, QMainWindow
from qfluentwidgets import FluentWindow

app = QApplication(sys.argv)
window = FluentWindow()

print(f"Is instance of QMainWindow: {isinstance(window, QMainWindow)}")
print(f"Has setStatusBar: {hasattr(window, 'setStatusBar')}")
print(f"Window layout: {window.layout()}")
if window.layout():
    print(f"Window layout class: {window.layout().__class__.__name__}")

try:
    window.setStatusBar(None)
    print("setStatusBar(None) call successful")
except Exception as e:
    print(f"setStatusBar call failed: {e}")
