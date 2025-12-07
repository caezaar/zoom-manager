# Fix: Status Bar Removal

## Problem
The user requested the complete removal of the Status Bar from the application.

## Solution
Removed all references to `CustomStatusBar` and the status bar widget from `ui/main_window.py`. Deleted the `ui/components/status_bar.py` file. Reverted the layout changes that were previously made to accommodate the status bar, restoring the default `FluentWindow` layout structure.

### Changes
-   **Modified `ui/main_window.py`**:
    -   Removed `CustomStatusBar` import.
    -   Removed `self.status_bar` instantiation.
    -   Removed the `content_container` and `QVBoxLayout` that wrapped the stacked widget and status bar.
    -   Commented out or removed calls to `self.status_bar` in `update_connection_status`, `start_background_upload`, `on_upload_finished`, and `show_notification`.
-   **Deleted `ui/components/status_bar.py`**.

## Verification
-   **Automated Verification**: Ran `scripts/verify_ui.py` to ensure the application initializes without errors after the removal.
-   **Visual Verification**: (Pending User Confirmation) The application should now display without a status bar.
