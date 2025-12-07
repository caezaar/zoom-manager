
import pytest
from unittest.mock import MagicMock
from services.booking_service import BookingService
from datetime import datetime

class TestBookingValidation:
    """Tests for BookingService.create_booking validation and logic."""
    
    @pytest.fixture
    def mock_repos(self):
        return {
            "order_repo": MagicMock(),
            "finance_repo": MagicMock(),
            "time_service": MagicMock(),
            "service_repo": MagicMock()
        }

    @pytest.fixture
    def booking_service(self, mock_repos):
        return BookingService(
            mock_repos["order_repo"],
            mock_repos["finance_repo"],
            mock_repos["time_service"],
            mock_repos["service_repo"]
        )

    def test_create_booking_success(self, booking_service, mock_repos):
        """Test successful booking creation with mocked repositories."""
        # Setup
        mock_repos["time_service"].get_current_time.return_value = datetime(2023, 10, 27, 10, 0, 0)
        mock_repos["order_repo"].save_new_order.return_value = 123
        
        booking_data = {
            "client_name": "Test Client",
            "phone": "0123456789",
            "paid_amount": 100,
            "items": [
                {
                    "service_name": "Test Service",
                    "price": 200,
                    "qty": 1,
                    "notes": "Note",
                    # Extras
                    "with_female": False,
                    "female_price": 0,
                    "is_instant": True,
                    "instant_price": 50,
                    "gift_ids": [1, 2]
                }
            ],
            # Optional fields
            "event_date": None,
            "event_time": None,
            "delivery_date": None,
            "extra_data": {}
        }
        
        # Action
        success, result = booking_service.create_booking(booking_data)
        
        # Assertions
        assert success is True
        assert result == 123
        
        # Verify save_new_order called with correct args
        mock_repos["order_repo"].save_new_order.assert_called_once()
        call_args = mock_repos["order_repo"].save_new_order.call_args[1]
        
        assert call_args["client_name"] == "Test Client"
        assert call_args["phone"] == "0123456789"
        assert call_args["total"] == 200  # 200 * 1
        assert call_args["paid"] == 100
        assert call_args["created_at"] == datetime(2023, 10, 27, 10, 0, 0)
        
        # Check items structure passed to repo
        items_passed = call_args["items_data"]
        assert len(items_passed) == 1
        row = items_passed[0]
        # 0: name, 1: price, ..., 6: is_instant, 7: instant_price, ..., 10: gift_ids
        assert row[0] == "Test Service"
        assert row[1] == 200
        assert row[6] is True
        assert row[7] == 50
        assert row[10] == [1, 2]

    def test_create_booking_failure(self, booking_service, mock_repos):
        """Test booking creation failure handling."""
        mock_repos["time_service"].get_current_time.return_value = datetime.now()
        mock_repos["order_repo"].save_new_order.side_effect = Exception("DB Error")
        
        booking_data = {
            "client_name": "Fail Client",
            "phone": "000",
            "paid_amount": 0,
            "items": []
        }
        
        success, result = booking_service.create_booking(booking_data)
        
        assert success is False
        assert "DB Error" in str(result)
