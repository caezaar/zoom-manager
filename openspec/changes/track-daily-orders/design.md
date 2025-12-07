# Design: Daily Orders Tracking

## Backend

### `BookingService.get_daily_activity(date)`
We will add a new method to `BookingService` (or `FinanceService`, but `BookingService` seems more appropriate for "Orders") to fetch and merge activity.

**Logic:**
1.  **Fetch Delivered Orders**:
    *   Query `OrderRepository` for orders where `delivery_date == date` AND `status == 'delivered'`.
    *   Map to `ActivityItem` (type="Delivered", time=N/A or 00:00 if not tracked, order_id, client_name).
2.  **Fetch Payments**:
    *   Query `PaymentRepository` for payments where `date == date`.
    *   Map to `ActivityItem` (type="Payment", time=payment.date, order_id, client_name, amount).
3.  **Merge & Sort**:
    *   Combine lists.
    *   Sort by timestamp (descending).

### Data Structures
We might need a lightweight DTO or dictionary for `ActivityItem`:
```python
{
    "type": "delivered" | "payment_partial" | "payment_full",
    "order_id": int,
    "client_name": str,
    "amount": Decimal (optional),
    "timestamp": datetime,
    "details": str
}
```

## UI

### `DailyActivityWidget` (Dashboard)
- **Location**: Added to `HomePage` layout (likely below Stats Cards or alongside Featured Cards).
- **Content**: List of last 5 items.
- **Actions**:
    - Click Item -> Open `OrderDetailsDialog`.
    - Click "More" -> Open `DailyActivityDialog`.

### `DailyActivityDialog`
- **Type**: `QDialog` (using `ModernDialog` base).
- **Layout**:
    - Title: "سجل النشاط اليومي" (Daily Activity Log).
    - Content: `QTableWidget` or `QListView`.
    - Pagination Controls: "Previous", "Page X", "Next".
- **Columns**:
    - Time
    - Client Name
    - Type (Delivered/Payment)
    - Amount (if payment)
    - Status
    - Action (View Details button)

## Dependencies
- `BookingService`
- `FinanceService`
- `OrderRepository`
- `PaymentRepository`
