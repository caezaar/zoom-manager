# Implementation Plan - Unified Search & Filter System

## Goal
Implement a unified, reusable search and filtering component (`UnifiedFilterWidget`) and integrate it into the Finance and Orders pages. This will standardize the UI and enable date-range filtering and server-side search optimization.

## User Review Required
> [!IMPORTANT]
> **Date Range Logic**: I will update the repositories to support "Date Range" (From -> To). If a user only picks one date, it will act as a single-day filter.
> **Finance Page**: The "Daily Report" will now be able to show data for *any* selected day, not just "Today".

## Proposed Changes

### 1. New UI Component
#### [NEW] [unified_filter.py](file:///c:/Users/MSY/ZoomManager/ui/components/unified_filter.py)
- Create `UnifiedFilterWidget` class.
- **Features**:
    - Search Text Input (with debounce/delay to avoid spamming queries).
    - Date Range Inputs (From Date, To Date).
    - "Apply" button (or auto-trigger).
    - Signals: `filter_changed(criteria: dict)` where criteria includes `{'query': str, 'start_date': date, 'end_date': date}`.

### 2. Database Layer Refactoring
#### [MODIFY] [finance_repo.py](file:///c:/Users/MSY/ZoomManager/database/repositories/finance_repo.py)
- Update `get_daily_report` to accept `target_date` argument.
- Ensure all queries inside it use `target_date` instead of `datetime.date.today()`.

#### [MODIFY] [order_repo.py](file:///c:/Users/MSY/ZoomManager/database/repositories/order_repo.py)
- Update `get_all_orders` to accept `start_date` and `end_date` instead of a single `date_filter`.
- Update SQL queries to use `BETWEEN` or `>=` and `<=` logic.

### 3. UI Integration
#### [MODIFY] [finance_page.py](file:///c:/Users/MSY/ZoomManager/ui/finance_page.py)
- Replace `QDateEdit` and Search Button with `UnifiedFilterWidget`.
- Update `load_data` to use the new date from the widget.

#### [MODIFY] [orders_page.py](file:///c:/Users/MSY/ZoomManager/ui/orders_page.py)
- Replace `ModernLineEdit` (Search) and `ModernDateEdit` with `UnifiedFilterWidget`.
- Update `OrderLoader` thread to pass date ranges to the service/repo.

## Verification Plan

### Automated Tests
- None (Manual verification preferred for UI).

### Manual Verification
1. **Finance Page**:
   - Open Finance Page.
   - Change date to yesterday.
   - Verify numbers change and match yesterday's data.
   - Verify "Transactions" table updates.
2. **Orders Page**:
   - Open Orders Page.
   - Search for a client name. Verify results.
   - Select a Date Range (e.g., last week).
   - Verify orders within that range appear.
