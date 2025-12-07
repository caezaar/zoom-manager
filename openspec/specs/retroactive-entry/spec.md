# retroactive-entry Specification

## Purpose
TBD - created by archiving change add-retroactive-data-entry. Update Purpose after archive.
## Requirements
### Requirement: Global Time Context
The system MUST allow the user to set a global "effective date" that overrides the current system date for all data entry operations.

#### Scenario: User activates Time Travel
- GIVEN the application is running
- WHEN the user selects a past date (e.g., "2023-01-01") in the Time Travel control
- THEN the application enters "Time Travel Mode"
- AND the UI displays a prominent indicator (e.g., "RETROACTIVE MODE: 2023-01-01")
- AND all subsequent new records (bookings, payments) default to "2023-01-01"

#### Scenario: User records payment in Time Travel
- GIVEN Time Travel Mode is active for "2023-01-01"
- WHEN the user records a new payment of 100 SAR
- THEN the payment record date is saved as "2023-01-01"
- AND the payment appears in the daily report for "2023-01-01"

#### Scenario: Disabling Time Travel
- GIVEN Time Travel Mode is active
- WHEN the user clicks "Return to Present"
- THEN the application context reverts to the current system `datetime.now()`
- AND the UI indicator is removed

