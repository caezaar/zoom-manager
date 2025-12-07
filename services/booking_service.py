import datetime


class BookingService:
    def __init__(self, order_repo, finance_repo, time_service, service_repo):
        self.order_repo = order_repo
        self.finance_repo = finance_repo  # This is actually PaymentRepository based on main.py injection
        self.time_service = time_service
        self.service_repo = service_repo

    def create_booking(self, booking_data):
        """
        Creates a new booking (Order) from the booking page data.
        Params:
            booking_data (dict): Data collected from BookingPage
        Returns:
            (bool, any): (Success, Result/Error Message)
        """
        try:
            # Prepare items for repo
            items_list = []
            total_price = 0

            for item in booking_data["items"]:
                # Ensure order matches repo expectation:
                # 0: name, 1: price, 2: qty, 3: notes,
                # 4: with_female, 5: female_price,
                # 6: is_instant, 7: instant_price,
                # 8: is_by_name, 9: by_name_price,
                # 10: gift_ids

                # Calculate row total
                # Item price in booking_data is already unit price + extras
                total_price += item["price"] * item["qty"]

                row = [
                    item["service_name"],
                    item["price"],
                    item["qty"],
                    item.get("notes", ""),
                    item.get("with_female", False),
                    item.get("female_price", 0),
                    item.get("is_instant", False),
                    item.get("instant_price", 0),
                    item.get("is_by_name", False),
                    item.get("by_name_price", 0),
                    item.get("gift_ids", []),
                ]
                items_list.append(row)

            # Use TimeService for created_at (Time Travel awareness)
            created_at = self.time_service.get_current_time()

            order_id = self.order_repo.save_new_order(
                client_name=booking_data["client_name"],
                phone=booking_data["phone"],
                total=total_price,
                paid=booking_data["paid_amount"],
                items_data=items_list,
                event_date=booking_data.get("event_date"),
                event_time=booking_data.get("event_time"),
                delivery_date=booking_data.get("delivery_date"),
                extra_data=booking_data.get("extra_data"),
                created_at=created_at,
            )

            return True, order_id

        except Exception as e:
            return False, str(e)

    def get_dashboard_featured_events(self):
        """
        Fetches the next upcoming Wedding and Video events for the dashboard.
        Returns: {'wedding': Order|None, 'video': Order|None}
        """
        # Efficiently fetch service names for flags
        wedding_service_names, video_service_names = (
            self.service_repo.get_dashboard_service_names()
        )

        # Fallback keywords if no categories are flagged
        if not wedding_service_names:
            wedding_service_names = {"زفاف", "فرح", "خطوبة", "wedding"}
        if not video_service_names:
            video_service_names = {"فيديو", "video", "سيشن"}

        # Use efficient DB queries
        wedding_event = self.order_repo.get_next_event_by_services(
            wedding_service_names
        )
        video_event = self.order_repo.get_next_event_by_services(video_service_names)

        return {"wedding": wedding_event, "video": video_event}

    def get_orders(self, query="", start_date=None, end_date=None, category_ids=None):
        """
        Fetches orders based on filters.
        """
        if category_ids:
            # Note: get_orders_by_categories currently only supports single date_filter or none.
            # For now, we might need to filter by date manually or update repo.
            # Given the plan focused on get_all_orders, we'll use get_all_orders and filter by category in memory
            # OR update get_orders_by_categories.
            # Let's use get_all_orders (which now supports ranges) and filter by category in Python to ensure consistency
            # without changing too many repo methods at once, unless performance is critical.
            # Actually, get_orders_by_categories logic is complex (joins).
            # Let's update get_orders_by_categories in repo? No, not in plan.
            # Let's try to pass date_filter as start_date if it's single day?
            # But we want range.
            # Let's use get_all_orders and filter categories here.
            # Use get_orders_by_categories which supports filtering by category.
            # Ideally we should update it to support ranges better, but we can filter in memory or pass single date.

            # Let's update the signature to:
            orders = self.order_repo.get_orders_by_categories(
                category_ids, date_filter=start_date if start_date == end_date else None
            )

            if start_date and start_date != end_date:
                orders = [
                    o
                    for o in orders
                    if (
                        o.order_date.date() >= start_date
                        and o.order_date.date() <= end_date
                    )
                ]

            if query:
                orders = [
                    o
                    for o in orders
                    if query in o.client_name or query in o.phone or str(o.id) in query
                ]
            return orders
        else:
            return self.order_repo.get_all_orders(
                query, start_date=start_date, end_date=end_date
            )

    def get_order_details(self, order_id):
        return self.order_repo.get_order_by_id(order_id)

    def delete_order(self, order_id):
        return self.order_repo.delete_order(order_id)

    def get_all_categories(self):
        """
        Fetches all service categories.
        """
        return self.service_repo.get_all_categories()

    def get_services_by_category(self, category_id):
        """
        Fetches services for a specific category.
        """
        return self.service_repo.get_services_by_category(category_id)

    def get_service_details(self, service_id):
        """
        Fetches full details for a service including gifts.
        """
        return self.service_repo.get_service_details(service_id)

    def get_order_by_id(self, order_id):
        """
        Fetches a single order by ID.
        """
        return self.order_repo.get_order_by_id(order_id)

    def get_unpaid_orders(self, days=None, start_date=None, end_date=None):
        """
        Fetches unpaid orders based on days or date range.
        """
        return self.order_repo.get_unpaid_orders(days, start_date, end_date)

    def get_daily_service_counts(self, date):
        """
        Fetches service counts for a specific date.
        """
        return self.order_repo.get_daily_service_counts(date)

    def get_all_services(self):
        return self.service_repo.get_all_services()

    def update_order(self, order_id, client_name, phone, items_data, event_date=None):
        return self.order_repo.update_order(
            order_id, client_name, phone, items_data, event_date
        )

    def toggle_order_status(self, order_id):
        return self.order_repo.toggle_order_status(order_id)



    def update_gift_delivery_status(self, gift_entry_id, new_status):
        return self.order_repo.update_gift_delivery_status(gift_entry_id, new_status)

    def get_daily_activity(self, date):
        """
        Fetches daily activity:
        1. Orders delivered on this date.
        2. Payments made on this date.
        Returns a list of dicts sorted by time (descending).
        """
        activity = []

        # 1. Payments
        payments = self.finance_repo.get_daily_payments(date)
        for p in payments:
            activity.append(
                {
                    "type": "payment",
                    "time": p.date,
                    "client_name": p.order.client_name if p.order else "عميل غير مسجل",
                    "amount": p.amount,
                    "details": f"دفعة: {p.amount} ج.م",
                    "order_id": p.order_id,
                    "status": "payment",
                }
            )

        # 2. Delivered Orders
        delivered_orders = self.order_repo.get_delivered_orders_by_date(date)
        for o in delivered_orders:
            # For delivered orders, we might not have a specific "time" of delivery if it's just a date.
            # We can use order_date or set a default time (e.g., end of day or 00:00).
            # Or if we tracked "delivered_at", we would use that.
            # Since we only have delivery_date (Date), let's use datetime.combine(date, datetime.min.time())
            # But to make it appear relevant, maybe we just use the date.
            # However, sorting requires comparable types. Payments have datetime.
            # Let's convert delivery date to datetime at 12:00 PM or similar to place it in the middle?
            # Or just 00:00.

            # Note: If an order is delivered AND paid on the same day, it might appear twice?
            # Yes, one as "Delivered" and one as "Payment". This is acceptable/desired.

            time_val = datetime.datetime.combine(
                o.delivery_date, datetime.datetime.min.time()
            )

            activity.append(
                {
                    "type": "delivered",
                    "time": time_val,
                    "client_name": o.client_name,
                    "amount": 0,  # Not a financial transaction per se, though it might imply final payment
                    "details": "تم التسليم",
                    "order_id": o.id,
                    "status": "delivered",
                }
            )

        return sorted(activity, key=lambda x: x["time"], reverse=True)

    def get_recent_bookings(self, limit=5):
        """
        Fetches the most recent bookings.
        """
        # Use DB limit
        orders = self.order_repo.get_all_orders(limit=limit)
        return orders
