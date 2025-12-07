from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, desc, or_
from ..models import (
    Order,
    OrderItem,
    Service,
    ServiceCategory,
    OrderItemGift,
)
from ..core import BaseRepository
from utils.logger import setup_logger
from .base_repo import log_db_activity
import datetime
from decimal import Decimal
import json

logger = setup_logger("order_repo")


class OrderRepository(BaseRepository[Order]):
    def __init__(self, db: Session):
        super().__init__(db, Order)

    def save_new_order(
        self,
        client_name,
        phone,
        total,
        paid,
        items_data,
        event_date=None,
        event_time=None,
        delivery_date=None,
        extra_data=None,
        created_at=None,
    ):
        try:
            remaining = total - paid
            order = Order(
                client_name=client_name,
                phone=phone,
                total_price=total,
                paid_amount=paid,
                remaining_amount=remaining,
                event_date=event_date,
                event_time=event_time,
                delivery_date=delivery_date,
                extra_data=(
                    json.dumps(extra_data, ensure_ascii=False)
                    if isinstance(extra_data, dict)
                    else extra_data
                ),
                order_date=created_at,
            )
            self.db.add(order)
            self.db.flush()  # Get ID

            for item in items_data:
                # item structure:
                # 0: name, 1: price, 2: qty, 3: notes,
                # 4: with_female, 5: female_price,
                # 6: is_instant, 7: instant_price,
                # 8: is_by_name, 9: by_name_price,
                # 10: gift_ids (list of ints)

                with_female = False
                female_price = 0
                is_instant = False
                instant_price = 0
                is_by_name = False
                by_name_price = 0
                gift_ids = []

                if len(item) >= 6:
                    with_female = item[4]
                    female_price = item[5]

                if len(item) >= 11:
                    is_instant = item[6]
                    instant_price = item[7]
                    is_by_name = item[8]
                    by_name_price = item[9]
                    gift_ids = item[10]

                oi = OrderItem(
                    order_id=order.id,
                    service_name=item[0],
                    price=item[1],
                    qty=item[2],
                    notes=item[3],
                    with_female_photographer=with_female,
                    female_photographer_price=female_price,
                    is_instant=is_instant,
                    instant_price=instant_price,
                    is_by_name=is_by_name,
                    by_name_price=by_name_price,
                )
                self.db.add(oi)
                self.db.flush()  # Get OrderItem ID

                # Add Gifts
                if gift_ids:
                    for gid in gift_ids:
                        oig = OrderItemGift(order_item_id=oi.id, gift_item_id=gid)
                        self.db.add(oig)

            self.db.commit()
            log_db_activity(
                self.db,
                "System",
                "CREATE_ORDER",
                f"Created Order #{order.id} for {client_name}",
            )
            return order.id
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error in save_new_order: {e}")
            raise e

    def update_order(self, oid, client_name, phone, items_data, event_date=None):
        try:
            order = self.get_by_id(oid)
            if not order:
                return False

            # Update Basic Info
            order.client_name = client_name
            order.phone = phone
            if event_date:
                order.event_date = event_date

            # Recalculate Total
            total = 0

            # Remove old items
            self.db.query(OrderItem).filter(OrderItem.order_id == oid).delete()

            # Add new items
            for item in items_data:
                # item = (name, price, qty, notes)
                price = Decimal(str(item[1]))
                qty = int(item[2])
                total += price * qty
                oi = OrderItem(
                    order_id=oid,
                    service_name=item[0],
                    price=price,
                    qty=qty,
                    notes=item[3],
                )
                self.db.add(oi)

            order.total_price = total
            order.remaining_amount = total - order.paid_amount

            self.db.commit()
            return True
        except Exception as e:
            logger.error(f"Error updating order {oid}: {e}")
            self.db.rollback()
            return False

    def delete_order(self, oid):
        try:
            # Check existence first or let delete handle it?
            # Existing logic logs before delete commit.
            log_db_activity(self.db, "System", "DELETE_ORDER", f"Deleted Order #{oid}")
            return self.delete(oid, commit=True)
        except Exception as e:
            logger.error(f"Error deleting order {oid}: {e}")
            return False

    def get_all_orders(self, query="", start_date=None, end_date=None, limit=None):
        q = self.db.query(Order)

        if start_date:
            q = q.filter(func.date(Order.order_date) >= str(start_date))
        if end_date:
            q = q.filter(func.date(Order.order_date) <= str(end_date))

        if query:
            search = f"%{query}%"
            q = q.filter((Order.client_name.like(search)) | (Order.phone.like(search)))

        q = q.options(joinedload(Order.items)).order_by(desc(Order.order_date))
        if limit:
            q = q.limit(limit)
        return q.all()

    def get_order_full_details(self, oid):
        order = self.get_by_id(oid)
        items = self.db.query(OrderItem).filter(OrderItem.order_id == oid).all()
        return order, items

    def toggle_order_status(self, oid):
        try:
            order = self.get_by_id(oid)
            if order:
                order.status = "delivered" if order.status == "pending" else "pending"
                log_db_activity(
                    self.db,
                    "System",
                    "UPDATE_ORDER",
                    f"Toggled status for Order #{oid} to {order.status}",
                )
                self.db.commit()
                return True, order.status
            return False, None
        except Exception as e:
            logger.error(f"Error toggling order status {oid}: {e}")
            self.db.rollback()
            return False, None

    def update_order_payment(self, oid, total):
        try:
            total = Decimal(str(total))
            self.update(oid, paid_amount=total, remaining_amount=0)
        except Exception as e:
            logger.error(f"Error updating order payment {oid}: {e}")
            self.db.rollback()

    def get_unpaid_orders(self, days=None, start_date=None, end_date=None):
        query = self.db.query(Order).filter(Order.remaining_amount > 0)

        if days:
            cutoff = datetime.date.today() - datetime.timedelta(days=days)
            query = query.filter(func.date(Order.order_date) >= str(cutoff))
        elif start_date and end_date:
            query = query.filter(
                func.date(Order.order_date) >= str(start_date),
                func.date(Order.order_date) <= str(end_date),
            )

        return (
            query.options(joinedload(Order.items))
            .order_by(Order.order_date.desc())
            .all()
        )

    def get_order_by_id(self, order_id):
        # Wrapper for existing calls to use consistent naming if expected by UI
        return self.get_by_id(order_id)

    def update_gift_delivery_status(self, gift_entry_id, is_delivered):
        try:
            entry = self.db.get(OrderItemGift, gift_entry_id)
            if entry:
                entry.is_delivered = is_delivered
                entry.delivered_at = datetime.datetime.now() if is_delivered else None
                self.db.commit()
                return True
            return False
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating gift status {gift_entry_id}: {e}")
            return False

    def get_upcoming_events(self, days=7, category_ids=None):
        today = datetime.date.today()
        limit_date = today + datetime.timedelta(days=days)

        query = self.db.query(Order).filter(
            Order.event_date >= today, Order.event_date <= limit_date
        )

        if category_ids:
            subquery = (
                self.db.query(OrderItem.order_id)
                .join(Service, Service.name == OrderItem.service_name)
                .filter(Service.category_id.in_(category_ids))
                .distinct()
            )
            query = query.filter(Order.id.in_(subquery))

        return query.order_by(Order.event_date.asc()).all()

    def get_next_event_by_services(self, service_names):
        if not service_names:
            return None

        today = datetime.date.today()
        filters = [OrderItem.service_name.ilike(f"%{name}%") for name in service_names]
        subquery = self.db.query(OrderItem.order_id).filter(
            OrderItem.order_id == Order.id, or_(*filters)
        )

        return (
            self.db.query(Order)
            .filter(Order.event_date >= today, subquery.exists())
            .order_by(Order.event_date.asc())
            .first()
        )

    def get_orders_by_category(self, category_id):
        subquery = (
            self.db.query(OrderItem.order_id)
            .join(Service, Service.name == OrderItem.service_name)
            .filter(Service.category_id == category_id)
            .distinct()
        )

        return (
            self.db.query(Order)
            .options(joinedload(Order.items))
            .filter(Order.id.in_(subquery))
            .order_by(desc(Order.order_date))
            .all()
        )

    def get_orders_by_categories(self, category_ids, date_filter=None):
        if not category_ids:
            return []

        try:
            clean_ids = (
                [int(x) for x in category_ids]
                if isinstance(category_ids, (list, tuple))
                else [int(category_ids)]
            )
        except:
            logger.error(f"Invalid category_ids: {category_ids}")
            return []

        subquery = (
            self.db.query(OrderItem.order_id)
            .join(Service, Service.name == OrderItem.service_name)
            .filter(Service.category_id.in_(clean_ids))
            .distinct()
        )

        try:
            order_ids = [r[0] for r in subquery.all()]
        except Exception as e:
            logger.error(f"Error executing subquery: {e}")
            return []

        if not order_ids:
            return []

        q = self.db.query(Order).filter(Order.id.in_(order_ids))

        if date_filter:
            q = q.filter(func.date(Order.order_date) == str(date_filter))

        return q.options(joinedload(Order.items)).order_by(desc(Order.order_date)).all()

    def get_daily_service_counts(self, target_date):
        results = (
            self.db.query(
                ServiceCategory.name.label("cat_name"),
                OrderItem.service_name,
                func.sum(OrderItem.qty).label("total_qty"),
                func.sum(OrderItem.price * OrderItem.qty).label("total_price"),
            )
            .join(Order, Order.id == OrderItem.order_id)
            .join(Service, Service.name == OrderItem.service_name)
            .join(ServiceCategory, ServiceCategory.id == Service.category_id)
            .filter(func.date(Order.order_date) == target_date)
            .group_by(ServiceCategory.name, OrderItem.service_name)
            .all()
        )

        return [
            {
                "category_name": r.cat_name,
                "service_name": r.service_name,
                "count": int(r.total_qty),
                "total_price": float(r.total_price),
            }
            for r in results
        ]

    def get_delivered_orders_by_date(self, target_date):
        return (
            self.db.query(Order)
            .filter(Order.delivery_date == target_date, Order.status == "delivered")
            .order_by(desc(Order.order_date))
            .all()
        )
