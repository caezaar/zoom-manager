from sqlalchemy.orm import Session
from sqlalchemy import func
from ..models import OrderPayment, Order
from utils.logger import setup_logger
import datetime

logger = setup_logger("payment_repo")


class PaymentRepository:
    def __init__(self, db: Session):
        self.db = db

    def add_payment(self, order_id, amount, date, notes=None, created_by=None):
        try:
            payment = OrderPayment(
                order_id=order_id,
                amount=amount,
                date=date,
                notes=notes,
                created_by=created_by,
            )
            self.db.add(payment)
            # Note: Commit is handled by the service to ensure atomicity with Order update
            return payment
        except Exception as e:
            logger.error(f"Error adding payment: {e}")
            return None

    def get_payments_by_order(self, order_id):
        return (
            self.db.query(OrderPayment)
            .filter(OrderPayment.order_id == order_id)
            .order_by(OrderPayment.date.desc())
            .all()
        )

    def get_daily_payments(self, date):
        # Filter by date (ignoring time)
        start_of_day = datetime.datetime.combine(date, datetime.time.min)
        end_of_day = datetime.datetime.combine(date, datetime.time.max)

        return (
            self.db.query(OrderPayment)
            .filter(OrderPayment.date >= start_of_day, OrderPayment.date <= end_of_day)
            .all()
        )

    def get_daily_payments_aggregated(self, date):
        """
        Aggregates payments by order_id for a given date.
        Returns list of (Order, total_amount).
        """
        from sqlalchemy.orm import subqueryload

        start_of_day = datetime.datetime.combine(date, datetime.time.min)
        end_of_day = datetime.datetime.combine(date, datetime.time.max)

        return (
            self.db.query(Order, func.sum(OrderPayment.amount).label("total_amount"))
            .join(OrderPayment, Order.id == OrderPayment.order_id)
            .filter(OrderPayment.date >= start_of_day, OrderPayment.date <= end_of_day)
            .group_by(Order.id)
            .options(subqueryload(Order.items))
            .all()
        )
