# Tasks: Implement Time Travel Mode

- [ ] **Core**: Create `TimeService` in `services/time_service.py` <!-- id: 0 -->
- [ ] **Core**: Register `TimeService` in `ServiceContainer` <!-- id: 1 -->
- [ ] **Refactor**: Update `FinanceService` to use `TimeService` for default dates <!-- id: 2 -->
- [ ] **Refactor**: Update `BookingService` to use `TimeService` for default dates <!-- id: 3 -->
- [ ] **UI**: Create `TimeTravelControl` widget (date picker + toggle) <!-- id: 4 -->
- [ ] **UI**: Integrate `TimeTravelControl` into `MainWindow` title bar or sidebar <!-- id: 5 -->
- [ ] **UI**: Implement visual theme/indicator for active Time Travel mode <!-- id: 6 -->
- [ ] **Test**: Verify payments recorded in Time Travel mode have correct past dates <!-- id: 7 -->
- [ ] **Test**: Verify bookings created in Time Travel mode have correct past dates <!-- id: 8 -->
