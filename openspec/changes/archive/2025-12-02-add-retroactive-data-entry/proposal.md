# Proposal: Time Travel Mode (Retroactive Data Entry)

## Goal
Enable users to enter data (bookings, payments, expenses) for past dates by switching the application's "current time" context. This "Time Travel Mode" will allow retroactive data entry without manually selecting dates for every transaction, ensuring data consistency and simplifying historical record-keeping.

## Context
Currently, the application assumes actions occur at `datetime.now()`. While some services accept a date parameter, the UI primarily defaults to the current system time. Users needing to backfill data must manually adjust dates for each entry, which is error-prone and tedious.

## Scope
- **Global Time Context**: Introduce a mechanism to override the application's concept of "now".
- **UI Indication**: Clearly visualize when the application is in "Time Travel Mode" (e.g., distinct theme or banner).
- **Service Integration**: Update core services (`FinanceService`, `BookingService`, `OrderRepository`) to respect the global time context.
- **Safety**: Prevent invalid operations (e.g., changing data in closed financial periods if applicable, though initially we will just warn).

## Non-Goals
- modifying the actual system clock.
- complex audit logging of *when* the entry was actually made vs. the effective date (standard logs will suffice).
