import sys
import os
import datetime
from decimal import Decimal

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.database import SessionLocal, Base, engine
from database.repositories.order_repo import OrderRepository
from database.repositories.finance_repo import FinanceRepository
from database.repositories.payment_repo import PaymentRepository
from services.booking_service import BookingService
from services.finance_service import FinanceService

# Mock TimeService
class MockTimeService:
    def get_current_time(self):
        return datetime.datetime.now()

def test_daily_activity():
    db = SessionLocal()
    try:
        # Setup Repos & Services
        order_repo = OrderRepository(db)
        payment_repo = PaymentRepository(db)
        finance_repo = FinanceRepository(db)
        time_service = MockTimeService()
        
        booking_service = BookingService(order_repo, payment_repo, time_service)
        # booking_service.finance_repo = finance_repo # REMOVED: BookingService expects PaymentRepository as 2nd arg


        # Create Test Data
        today = datetime.date.today()
        
        # 1. Create an Order and Mark as Delivered Today
        print("Creating Delivered Order...")
        order_id_1 = order_repo.save_new_order(
            client_name="Test Client Delivered",
            phone="123",
            total=Decimal(100),
            paid=Decimal(0),
            items_data=[("Service A", 100, 1, "", False, 0, False, 0, False, 0, [])],
            delivery_date=today,
            created_at=datetime.datetime.now()
        )
        # Manually set status to delivered
        order_1 = order_repo.get_order_by_id(order_id_1)
        order_1.status = "delivered"
        db.commit()
        
        # 2. Create an Order and Add Payment Today
        print("Creating Paid Order...")
        order_id_2 = order_repo.save_new_order(
            client_name="Test Client Payment",
            phone="456",
            total=Decimal(200),
            paid=Decimal(0),
            items_data=[("Service B", 200, 1, "", False, 0, False, 0, False, 0, [])],
            created_at=datetime.datetime.now()
        )
        payment_repo.add_payment(
            order_id_2, 
            Decimal(50), 
            datetime.datetime.now(), 
            "Test Payment", 
            "tester"
        )
        db.commit() # Commit explicitly as repo doesn't commit

        
        # 3. Fetch Activity
        print("Fetching Daily Activity...")
        activity = booking_service.get_daily_activity(today)
        
        print(f"Found {len(activity)} activities.")
        
        found_delivered = False
        found_payment = False
        
        for item in activity:
            print(f"- {item['type']}: {item['client_name']} ({item['details']})")
            if item['type'] == 'delivered' and item['order_id'] == order_id_1:
                found_delivered = True
            if item['type'] == 'payment' and item['order_id'] == order_id_2:
                found_payment = True
                
        if found_delivered and found_payment:
            print("SUCCESS: Both Delivered and Payment activities found.")
        else:
            print("FAILURE: Missing activities.")
            if not found_delivered: print("- Missing Delivered Order")
            if not found_payment: print("- Missing Payment")

        # Cleanup
        print("Cleaning up...")
        order_repo.delete_order(order_id_1)
        order_repo.delete_order(order_id_2)
        
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_daily_activity()
