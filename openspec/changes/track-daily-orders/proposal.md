# Daily Orders Tracking

## Goal
Add a "Daily Activity" feature to the Dashboard that tracks:
1.  Orders delivered today.
2.  Orders with payments made today (partial or full).

This provides a quick overview of the day's logistical and financial activity.

## Changes
1.  **Dashboard Widget**: A new widget displaying the last 5 activity items (Delivered/Paid).
2.  **Activity Dialog**: A "More" button opening a full, paginated list of the day's activity.
3.  **Order Details**: Clicking an item opens the existing Order Details dialog.
4.  **Backend Logic**: A new method to aggregate "Delivered" and "Paid" events for a specific date.

## User Review Required
- **Definition of "Delivered Today"**: We assume this means orders where `delivery_date` is today AND `status` is 'delivered'.
- **Pagination**: The "More" dialog will support pagination (e.g., 20 items per page).
