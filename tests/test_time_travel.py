import sys
import os
from datetime import datetime, date, timedelta
from unittest.mock import MagicMock

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from services.time_service import TimeService
from services.finance_service import FinanceService
from services.booking_service import BookingService

def test_time_travel():
    print("--- Starting Time Travel Test ---")
    
    # 1. Setup Mocks
    mock_payment_repo = MagicMock()
    mock_order_repo = MagicMock()
    mock_finance_repo = MagicMock()
    
    # 2. Setup TimeService
    time_service = TimeService()
    
    # 3. Setup Services
    finance_service = FinanceService(mock_payment_repo, mock_order_repo, mock_finance_repo, time_service)
    booking_service = BookingService(mock_order_repo, mock_payment_repo, time_service) # Note: 2nd arg is finance_repo in real code but mock here
    
    # 4. Test Default Time (Real Time)
    current_real = time_service.get_current_time()
    print(f"Default Time: {current_real}")
    assert abs((current_real - datetime.now()).total_seconds()) < 1, "Default time should be close to now"
    
    # 5. Test Time Travel
    travel_date = date(2020, 1, 1)
    print(f"Enabling Time Travel to: {travel_date}")
    time_service.set_time_travel_date(travel_date)
    
    current_travel = time_service.get_current_time()
    print(f"Travel Time: {current_travel}")
    assert current_travel.date() == travel_date, "Current time date should match travel date"
    
    # 6. Verify FinanceService uses Travel Time
    print("Testing FinanceService.add_expense...")
    finance_service.add_expense("Test Cat", 100, "Test Desc")
    
    # Check if add_expense was called with the travel date
    # args: category, amount, description, date=...
    call_args = mock_finance_repo.add_expense.call_args
    assert call_args, "add_expense should be called"
    passed_date = call_args.kwargs.get('date')
    print(f"FinanceService passed date: {passed_date}")
    assert passed_date.date() == travel_date, "FinanceService should use travel date"
    
    # 7. Verify BookingService uses Travel Time for Payments
    print("Testing BookingService payment date...")
    # Mock create_booking flow
    mock_order_repo.save_new_order.return_value = 123
    booking_data = {
        "client_name": "Test Client",
        "items": [{"service_name": "S1", "price": 100}],
        "paid_amount": 50
    }
    booking_service.create_booking(booking_data)
    
    # Check finance_repo.add_payment call
    # args: order_id, amount, date, ...
    payment_call_args = mock_payment_repo.add_payment.call_args # In test setup we passed mock_payment_repo as 2nd arg
    # Wait, in BookingService init: self.finance_repo = finance_repo
    # And it calls self.finance_repo.add_payment
    # So we should check the 2nd mock passed to BookingService constructor
    
    assert payment_call_args, "add_payment should be called"
    passed_payment_date = payment_call_args.kwargs.get('date')
    print(f"BookingService passed payment date: {passed_payment_date}")
    assert passed_payment_date.date() == travel_date, "BookingService should use travel date for payments"

    print("--- Test Passed Successfully ---")

if __name__ == "__main__":
    test_time_travel()
