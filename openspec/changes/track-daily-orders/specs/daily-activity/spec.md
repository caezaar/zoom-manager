# Spec: Daily Activity Tracking

## ADDED Requirements

### Requirement: Dashboard Widget
The dashboard SHALL include a new widget that displays a summary of the day's activity.
#### Scenario: Dashboard Widget Display
Given I am on the Dashboard
When I look at the "Daily Activity" section
Then I should see the last 5 activities (Delivered orders or Payments)
And each item should show the Client Name and Type.

### Requirement: Full Activity Log
The system SHALL provide a dialog to view the full history of the day's activity.
#### Scenario: View Full Activity Log
Given I am on the Dashboard
When I click the "More" button in the "Daily Activity" section
Then a dialog should open showing all daily activities
And the list should be paginated (e.g. 10 items per page).

### Requirement: Activity Details
Users SHALL be able to view the details of any order listed in the activity log.
#### Scenario: View Activity Details
Given I am viewing the Daily Activity list (Widget or Dialog)
When I click on an activity item
Then the Order Details dialog for that order should open.

### Requirement: Delivered Orders Tracking
The system SHALL track orders marked as "Delivered" on the current day.
#### Scenario: Delivered Orders
Given an order is marked as "Delivered" today
When I view the Daily Activity
Then I should see an entry for "Order Delivered".

### Requirement: Payments Tracking
The system SHALL track all payments received on the current day.
#### Scenario: Payments
Given a payment is recorded today
When I view the Daily Activity
Then I should see an entry for "Payment Received" with the amount.
