# Technical Design Document: ZoomManager New Features

## 1. Executive Summary
This document outlines the technical design for implementing three new features in the ZoomManager application:
1.  **Instant Delivery ("تسليم فوري")**: Optional service add-on with extra cost.
2.  **By Name Service ("بالاسم")**: Optional service add-on with extra cost.
3.  **Gift System**: A comprehensive system to manage gifts attached to album services, tracking their delivery status independently.

The design follows a **Layered Architecture** (UI, Business Logic, Data) to ensure loose coupling, maintainability, and scalability.

---

## 2. Architecture Blueprint

The system will be divided into four distinct layers:

### **Layer 1: Presentation (UI)**
*   **Responsibilities**: Rendering views, capturing user input, displaying data.
*   **Components**:
    *   `GiftManagerDialog`: Manage gift categories and items.
    *   `AddServiceDialog` (Updated): Configure Instant/By Name options and attach gifts.
    *   `BookingPage` (Updated): Select options during booking.
    *   `OrderDetailsDialog` (Updated): Manage gift delivery status.

### **Layer 2: Application (Business Logic)**
*   **Responsibilities**: Orchestrating workflows, business rules, calculations.
*   **Components**:
    *   `BookingService`: Handles order creation and price calculation logic.
    *   `GiftService`: Manages gift lifecycle and association logic.
    *   `DeliveryService`: Handles the state transitions of order items and gifts (Delivered/Pending).

### **Layer 3: Domain (Data Models)**
*   **Responsibilities**: Defining data structures and relationships.
*   **Components**:
    *   `Service` (Updated), `OrderItem` (Updated).
    *   `GiftCategory`, `GiftItem`.
    *   `ServiceGift` (Association).
    *   `OrderItemGift` (Tracking).

### **Layer 4: Infrastructure (Data Access)**
*   **Responsibilities**: Database interactions (CRUD).
*   **Components**:
    *   `GiftRepository`: Abstraction for gift data access.
    *   `ServiceRepository`: Abstraction for service data access.
    *   `OrderRepository`: Existing repository updated for new fields.

---

## 3. Database Schema Design

### 3.1. Service Updates (`services` table)
| Field | Type | Description |
| :--- | :--- | :--- |
| `allow_instant_delivery` | `Boolean` | Flag to enable the option. |
| `instant_delivery_price` | `Numeric(10,2)` | Extra cost for instant delivery. |
| `allow_by_name` | `Boolean` | Flag to enable the option. |
| `by_name_price` | `Numeric(10,2)` | Extra cost for "By Name". |

### 3.2. Order Item Updates (`order_items` table)
| Field | Type | Description |
| :--- | :--- | :--- |
| `is_instant` | `Boolean` | Was instant delivery selected? |
| `instant_price` | `Numeric(10,2)` | Price snapshot at booking time. |
| `is_by_name` | `Boolean` | Was "By Name" selected? |
| `by_name_price` | `Numeric(10,2)` | Price snapshot at booking time. |

### 3.3. New Tables for Gifts

**`gift_categories`**
*   `id`: PK
*   `name`: String (e.g., "Frames", "Watches")

**`gift_items`**
*   `id`: PK
*   `category_id`: FK -> `gift_categories.id`
*   `name`: String (e.g., "Frame 20x30")

**`service_gifts` (Many-to-Many)**
*   `service_id`: FK -> `services.id`
*   `gift_item_id`: FK -> `gift_items.id`
*   `default_qty`: Integer (Default 1)

**`order_item_gifts` (Delivery Tracking)**
*   `id`: PK
*   `order_item_id`: FK -> `order_items.id`
*   `gift_item_id`: FK -> `gift_items.id`
*   `is_delivered`: Boolean (Default False)
*   `delivered_at`: DateTime (Nullable)

---

## 4. Class Design & Responsibilities

### 4.1. Services (Business Logic)

#### `GiftService`
*   **Responsibility**: Manages the definition of gifts.
*   **Methods**:
    *   `create_category(name)`
    *   `create_gift_item(category_id, name)`
    *   `get_all_gifts_grouped()`: Returns gifts grouped by category for UI.

#### `ServiceService` (Refactored from direct Repo usage)
*   **Responsibility**: Manages Service definitions.
*   **Methods**:
    *   `create_service(data, gift_ids)`: Creates service and links gifts.
    *   `update_service(id, data, gift_ids)`

#### `BookingService` (Updated)
*   **Responsibility**: Calculates final price and creates order structure.
*   **Logic Update**:
    *   `calculate_item_price(item_data)`: Base + (Instant? * Price) + (ByName? * Price).
    *   `create_booking(...)`: When creating `OrderItem`, also create `OrderItemGift` records based on the `ServiceGift` definitions.

#### `DeliveryService`
*   **Responsibility**: Handles the delivery workflow.
*   **Methods**:
    *   `mark_gift_delivered(order_item_gift_id)`
    *   `mark_album_delivered(order_item_id)`
    *   `get_delivery_status(order_id)`: Returns status of all items and gifts.

### 4.2. Repositories (Data Access)

#### `GiftRepository`
*   **Methods**: `add_category`, `add_item`, `get_categories_with_items`.

#### `OrderRepository` (Updated)
*   **Methods**: `update_gift_delivery_status(id, status)`.

---

## 5. Design Patterns

1.  **Repository Pattern**: Already in use. We will strictly adhere to it for the new Gift entities to decouple business logic from SQLAlchemy.
2.  **DTO (Data Transfer Object)**: Use simple dictionaries or dataclasses to pass data between UI and Service layers (e.g., `BookingDTO`, `ServiceConfigDTO`) to avoid passing raw SQLAlchemy objects to the UI.
3.  **Strategy Pattern (Optional)**: For Price Calculation. If pricing rules get complex, we can encapsulate pricing logic (Instant, ByName, FemalePhotographer) into Strategy classes. For now, a simple calculation method in `BookingService` is sufficient.
4.  **Observer Pattern (Future)**: If delivery updates need to notify other parts of the system (e.g., SMS to client), we can implement an Observer.

---

## 6. Change Impact Simulation

### Scenario: Changing the "Instant Delivery" Price for a Service
*   **Action**: Admin updates the price in `ServiceDialog`.
*   **Impact**:
    *   `Service` table updated.
    *   **Existing Bookings**: UNAFFECTED. `OrderItem` stores the snapshot `instant_price` at the time of booking.
    *   **New Bookings**: Will use the new price.
*   **Safety**: Guaranteed by the snapshot field in `OrderItem`.

### Scenario: Deleting a Gift Item
*   **Action**: Admin deletes "Frame 20x30".
*   **Impact**:
    *   `ServiceGift`: Link removed.
    *   `OrderItemGift`: **Constraint Violation** if we try to delete a gift that is part of an active order.
    *   **Solution**: Soft Delete (add `is_active` flag to `GiftItem`) instead of hard delete.

---

## 7. Implementation Plan (Step-by-Step)

1.  **Database Migration**: Create new tables and update existing ones.
2.  **Repository Layer**: Implement `GiftRepository`.
3.  **Service Layer**: Implement `GiftService` and update `BookingService`.
4.  **UI - Gift Manager**: Create the screen to add categories/gifts.
5.  **UI - Service Dialog**: Add tabs for "Options" (Instant/By Name) and "Gifts".
6.  **UI - Booking**: Update the booking form to show checkboxes and dynamic price.
7.  **UI - Delivery**: Update Order Details to show the checklist of gifts.

## 8. Preventing Side Effects

*   **Isolation**: The Gift system is a separate module (`services/gift_service.py`, `database/repositories/gift_repo.py`). It interacts with Orders only via well-defined interfaces.
*   **Immutability**: Once an Order is created, its pricing and gift list are "frozen" in `order_items` and `order_item_gifts`. Changes to the master `Service` or `Gift` definitions do not propagate to historical data.
*   **Testing**: Unit tests for the Price Calculation logic to ensure the formula `Base + Instant + ByName` is always correct.
