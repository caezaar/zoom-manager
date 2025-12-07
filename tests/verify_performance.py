import sys
import os
import datetime
from decimal import Decimal

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.database import SessionLocal
from database.repositories.order_repo import OrderRepository
from database.repositories.finance_repo import FinanceRepository
from database.repositories.payment_repo import PaymentRepository
from services.booking_service import BookingService
from services.finance_service import FinanceService

# Mock TimeService
class MockTimeService:
    def get_current_time(self):
        return datetime.datetime.now()

def verify_performance():
    print("Starting Performance Verification...")
    db = SessionLocal()
    try:
        # Setup Repos & Services
        order_repo = OrderRepository(db)
        payment_repo = PaymentRepository(db)
        finance_repo = FinanceRepository(db)
        time_service = MockTimeService()
        
        booking_service = BookingService(order_repo, payment_repo, time_service)
        finance_service = FinanceService(payment_repo, order_repo, finance_repo, time_service)

        today = datetime.date.today()
        
        # 1. Setup Data for Finance Aggragation Test
        print("\n[1] Testing Finance Aggregation...")
        
        # Order A: Created Today, Paid 50 (New Booking)
        oa_id = order_repo.save_new_order(
            client_name="Client A (New)", phone="111", total=Decimal(100), paid=Decimal(0),
            items_data=[("Service A", 100, 1, "", False, 0, False, 0, False, 0, [])],
            created_at=datetime.datetime.now()
        )
        payment_repo.add_payment(oa_id, Decimal(50), datetime.datetime.now(), "Deposit", "user")
        
        # Order B: Created Yesterday, Paid 50 Today (Remaining Payment)
        yesterday = datetime.datetime.now() - datetime.timedelta(days=1)
        ob_id = order_repo.save_new_order(
            client_name="Client B (Old)", phone="222", total=Decimal(200), paid=Decimal(100),
            items_data=[("Service B", 200, 1, "", False, 0, False, 0, False, 0, [])],
            created_at=yesterday
        )
        # Add yesterday payment
        payment_repo.add_payment(ob_id, Decimal(100), yesterday, "Deposit", "user")
        # Add today's payment
        payment_repo.add_payment(ob_id, Decimal(50), datetime.datetime.now(), "Part 2", "user")
        
        db.commit()
        
        # Test get_daily_financial_report
        report = finance_service.get_daily_financial_report(today)
        print(f"Total Income: {report['total_income']}")
        print(f"Transactions: {len(report['transactions'])}")
        
        for t in report['transactions']:
            print(f" - {t['client']} | {t['type']} | {t['amount']} | {t['service']}")
            
        # Validations
        val_income = Decimal(50) + Decimal(50) # 100
        if report['total_income'] == val_income:
            print(">> Income Calculation CORRECT")
        else:
            print(f">> Income Calculation FAILED (Expected {val_income})")
            
        clients = [t['client'] for t in report['transactions']]
        if "Client A (New)" in clients and "Client B (Old)" in clients:
             print(">> Clients Found CORRECT")
        else:
             print(">> Clients Found FAILED")

        types = {t['client']: t['type'] for t in report['transactions']}
        if types["Client A (New)"] == "حجز جديد" and types["Client B (Old)"] == "سداد متبقي":
            print(">> Transaction Types CORRECT")
        else:
            print(f">> Transaction Types FAILED: {types}")

        # 2. Testing Booking Limit
        print("\n[2] Testing Booking Limit...")
        # We have 2 orders. created limit=1.
        recent = booking_service.get_recent_bookings(limit=1)
        print(f"Recent Bookings Count: {len(recent)}")
        if len(recent) == 1:
            print(">> Limit Check CORRECT")
        else:
            print(f">> Limit Check FAILED (Expected 1, got {len(recent)})")
            
        print("\nVerification Complete.")
        
    except Exception as e:
        print(f"CRITICAL ERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Cleanup (Optional, assuming test DF)
        if 'oa_id' in locals(): order_repo.delete_order(oa_id)
        if 'ob_id' in locals(): order_repo.delete_order(ob_id)
        db.close()

if __name__ == "__main__":
    verify_performance()
