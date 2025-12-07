# Design: Time Travel Mode

## Architecture

### 1. TimeService
A new core service `TimeService` will be introduced to the `ServiceContainer`.
- **Responsibility**: Maintain the current "application time".
- **API**:
    - `get_current_time() -> datetime`: Returns system time or the overridden "time travel" time.
    - `set_time_travel_date(date: datetime.date)`: Enables time travel mode.
    - `disable_time_travel()`: Resets to system time.
    - `is_time_travel_active() -> bool`: Returns status.

### 2. Service Integration
Existing services (`FinanceService`, `BookingService`) will be refactored to depend on `TimeService` instead of calling `datetime.now()` directly for business logic defaults.

**Example Change in `FinanceService`:**
```python
# Before
payment_date = datetime.datetime.combine(date, datetime.datetime.now().time())

# After
current_time = self.time_service.get_current_time()
payment_date = datetime.datetime.combine(date, current_time.time())
```

### 3. UI Layer
- **Activation**: A new control in the `MainWindow` (e.g., in the title bar or a dedicated "Tools" menu) to pick a date.
- **Visual Feedback**:
    - When active, the main window theme or a prominent status bar indicator will change color (e.g., to a "Retro" sepia or distinct blue) to warn the user they are modifying the past.
    - The window title will append `[TIME TRAVEL: YYYY-MM-DD]`.

## Data Integrity
- **Creation Timestamps**: Database models usually have `created_at`. We need to decide if `created_at` reflects the *actual* system time (audit trail) or the *effective* time.
    - **Decision**: `created_at` should reflect the *effective* time (Time Travel time) to maintain chronological sorting in simple queries.
    - **Audit**: If needed, we can add `real_created_at` later, but for this version, we simulate that the event happened in the past.

## Risks
- **Duplicate IDs**: If ID generation depends on time, collisions might occur. (Current IDs seem auto-incrementing or UUID, so low risk).
- **User Confusion**: Users might forget they are in time travel mode. Strong visual cues are mandatory.
