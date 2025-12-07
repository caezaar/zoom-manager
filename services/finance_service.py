from decimal import Decimal
import datetime


class FinanceService:
    def __init__(self, payment_repo, order_repo, finance_repo, time_service):
        self.payment_repo = payment_repo
        self.order_repo = order_repo
        self.finance_repo = finance_repo
        self.time_service = time_service

    def record_payment(self, order_id, amount, date, notes=None, user_name=None):
        """
        Records a payment for an order.
        Updates the order's paid/remaining amount and creates a payment record.
        """
        try:
            amount = Decimal(str(amount))
            if amount <= 0:
                return False, "المبلغ يجب أن يكون أكبر من صفر"

            order = self.order_repo.get_order_by_id(order_id)
            if not order:
                return False, "الحجز غير موجود"

            if amount > order.remaining_amount:
                return False, f"المبلغ أكبر من المتبقي ({order.remaining_amount})"

            # 1. Add Payment Record
            # Ensure date is datetime object
            if isinstance(date, datetime.date) and not isinstance(
                date, datetime.datetime
            ):
                # Use time from TimeService if available, or just combine with current time
                current_time = self.time_service.get_current_time().time()
                payment_date = datetime.datetime.combine(date, current_time)
            else:
                payment_date = date

            self.payment_repo.add_payment(
                order_id, amount, payment_date, notes, user_name
            )

            # 2. Update Order Balance
            order.paid_amount += amount
            order.remaining_amount = order.total_price - order.paid_amount

            if order.remaining_amount == 0:
                order.status = "delivered"  # Or whatever status implies fully paid/done

            # Commit transaction (both repo operations share the session)
            self.order_repo.db.commit()

            return True, "تم تسجيل الدفعة بنجاح"

        except Exception as e:
            self.order_repo.db.rollback()
            return False, f"خطأ في التسجيل: {str(e)}"

    def get_daily_financial_report(self, date):
        """
        Aggregates daily financial data using optimized SQL query.
        """
        report = {"total_income": Decimal(0), "transactions": []}

        # Use new efficient aggregation
        # Returns list of (Order, total_amount)
        results = self.payment_repo.get_daily_payments_aggregated(date)

        for order, total_amt in results:
            if total_amt is None:
                total_amt = Decimal(0)

            report["total_income"] += total_amt

            # Determine type
            is_new = False
            # Ensure we compare dates properly (order_date might be datetime)
            if order.order_date:
                order_dt = order.order_date
                if isinstance(order_dt, datetime.datetime):
                    order_dt = order_dt.date()
                if isinstance(date, datetime.datetime):
                    target_dt = date.date()
                else:
                    target_dt = date

                if order_dt == target_dt:
                    is_new = True

            trans_type = "حجز جديد" if is_new else "سداد متبقي"

            service_summary = (
                " / ".join([i.service_name for i in order.items]) if order.items else "-"
            )

            if not is_new and service_summary != "-":
                service_summary = f"باقي {service_summary}"

            entry = {
                "id": f"ord_{order.id}",  # distinct ID for UI
                "order_id": order.id,
                "client": order.client_name,
                "amount": total_amt,
                "type": trans_type,
                "service": service_summary,
                "notes": "",
            }

            report["transactions"].append(entry)

        return report

    def get_dashboard_stats(self):
        """
        Delegates to FinanceRepository to get dashboard statistics.
        """
        return self.finance_repo.get_dashboard_stats()

    def get_daily_report(self, target_date):
        return self.finance_repo.get_daily_report(target_date)

    def add_expense(self, category, amount, description, date=None):
        if date:
            if isinstance(date, datetime.date) and not isinstance(date, datetime.datetime):
                current_time_time = self.time_service.get_current_time().time()
                date = datetime.datetime.combine(date, current_time_time)
        else:
            date = self.time_service.get_current_time()

        return self.finance_repo.add_expense(category, amount, description, date=date)

    def update_expense(self, eid, category, amount, description):
        return self.finance_repo.update_expense(eid, category, amount, description)

    def delete_expense(self, eid):
        return self.finance_repo.delete_expense(eid)

    def get_monthly_summary(self, month, year):
        return self.finance_repo.get_monthly_summary(month, year)

    def get_daily_expenses(self, target_date):
        return self.finance_repo.get_daily_expenses(target_date)
