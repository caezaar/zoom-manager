import subprocess
import time
import sys
import os


def main():
    print("Starting Z-Manager System...")

    # Ensure we are in the root directory
    root_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(root_dir)

    # Start Receiver (Tray App)
    print("Launching Receiver (Z-Notify Client)...")
    # Use Popen to run in parallel
    receiver = subprocess.Popen(
        [sys.executable, "z_notify_client/main.py"], cwd=root_dir
    )

    # Wait a bit to let receiver initialize
    time.sleep(2)

    # Start Sender (Main App)
    print("Launching Sender (Main App)...")
    sender = subprocess.Popen([sys.executable, "main.py"], cwd=root_dir)

    print("Both processes launched.")
    print("Press Ctrl+C to stop both.")

    try:
        # Wait for sender to close (Main Window)
        sender.wait()

        # Once sender closes, kill receiver
        print("Main App closed. Stopping Receiver...")
        receiver.terminate()

    except KeyboardInterrupt:
        print("Stopping...")
        sender.terminate()
        receiver.terminate()


if __name__ == "__main__":
    main()
