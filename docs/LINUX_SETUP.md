# Linux Setup Guide

This guide describes how to run ZoomManager on Linux (Ubuntu/Debian based distributions).

## Prerequisites
- Python 3.8+
- `pip`
- System libraries for Qt5

## Installation

1. **Install System Dependencies**
   Sometimes binary wheels for PyQt5 require system libraries:
   ```bash
   sudo apt update
   sudo apt install -y python3-pyqt5 libxcb-cursor0
   ```
   *Note: `libxcb-cursor0` is a common missing dependency for Qt apps on recent Ubuntu versions.*

2. **Clone and Setup Virtual Environment**
   ```bash
   git clone <repository_url>
   cd ZoomManagerBeta_2.0
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install Python Libraries**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

- **Run Main App**:
  ```bash
  python main.py
  ```

- **Run Tray App (Receiver)**:
  ```bash
  python z_notify_client/main.py
  ```

- **Run Both (System Mode)**:
  ```bash
  python run_system.py
  ```

## Data Directory
On Linux, application data (databases, logs) is stored in:
`~/.local/share/ZoomManager`
