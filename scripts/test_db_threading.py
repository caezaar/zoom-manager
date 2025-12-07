import sys
import os
import threading

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.database import SessionLocal
from database.repositories.order_repo import OrderRepository


def thread_task():
    print("Thread started")
    db = SessionLocal()
    try:
        repo = OrderRepository(db)
        # Simulate the query that was failing
        orders = repo.get_all_orders(
            query="", start_date="2025-01-01", end_date="2025-12-31"
        )
        print(f"Query successful. Found {len(orders)} orders.")
    except Exception as e:
        print(f"Thread Error: {e}")
        import traceback

        traceback.print_exc()
    finally:
        db.close()
        print("Thread finished")


if __name__ == "__main__":
    print("Main thread starting")
    t = threading.Thread(target=thread_task)
    t.start()
    t.join()
    print("Main thread finished")
