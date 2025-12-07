import subprocess
import sys
import time


def run_integration_test():
    print("🚀 Starting Integration Test...")
    print("--------------------------------")

    # 1. Start Receiver (Z-Notify Client)
    print("🔔 Launching Z-Notify Receiver (Designer App)...")
    receiver_process = subprocess.Popen([sys.executable, "z_notify_client/main.py"])

    # Wait a bit for receiver to initialize
    time.sleep(2)

    # 2. Start Main App (Sender)
    print("💻 Launching ZoomManager (Receptionist App)...")
    main_process = subprocess.Popen([sys.executable, "main.py"])

    print("--------------------------------")
    print("✅ Both applications are running.")
    print("ℹ️  Instructions:")
    print("   1. In ZoomManager, go to Settings -> System.")
    print("   2. Set 'Designer IP' to '127.0.0.1'.")
    print("   3. Go to Orders Page and click the WhatsApp icon.")
    print("   4. Verify that the Receiver App (Tray Icon) opens the dialog.")
    print("--------------------------------")
    print("Press Ctrl+C to stop both applications.")

    try:
        while True:
            time.sleep(1)
            if receiver_process.poll() is not None:
                print("Receiver exited.")
                break
            if main_process.poll() is not None:
                print("Main App exited.")
                break
    except KeyboardInterrupt:
        print("\n🛑 Stopping applications...")
        receiver_process.terminate()
        main_process.terminate()
        print("Done.")


if __name__ == "__main__":
    run_integration_test()
