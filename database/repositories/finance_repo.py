from sqlalchemy.orm import Session
from sqlalchemy import func, extract, desc
from ..models import Expense, SalaryPayment, Order, Attendance
from ..core import BaseRepository
from utils.logger import setup_logger
from .base_repo import log_db_activity
import datetime
from decimal import Decimal

logger = setup_logger("finance_repo")


class FinanceRepository(BaseRepository[Expense]):
    def __init__(self, db: Session):
        super().__init__(db, Expense)

    def add_expense(self, category, amount, description, date=None):
        try:
            amount = Decimal(str(amount))
            exp = Expense(
                category=category, amount=amount, description=description, date=date
            )
            # Use BaseRepository's add but with custom logging
            self.db.add(exp)
            log_db_activity(
                self.db,
                "System",
                "ADD_EXPENSE",
                f"Added expense: {amount} ({category})",
            )
            self.db.commit()
            return True
        except Exception as e:
            logger.error(f"Error in add_expense: {e}")
            self.db.rollback()
            return False

    def update_expense(self, eid, category, amount, description):
        try:
            amount = Decimal(str(amount))
            return self.update(
                eid, category=category, amount=amount, description=description
            )
        except Exception as e:
            logger.error(f"Error updating expense {eid}: {e}")
            return False

    def delete_expense(self, eid):
        return self.delete(eid)

    def get_daily_report(self, target_date=None):
        if target_date is None:
            target_date = datetime.date.today()

        # 1. Totals (Expenses Only)
        salaries = (
            self.db.query(func.sum(SalaryPayment.amount))
            .filter(func.date(SalaryPayment.date) == target_date)
            .scalar()
            or 0
        )
        expenses = (
            self.db.query(func.sum(Expense.amount))
            .filter(func.date(Expense.date) == target_date)
            .scalar()
            or 0
        )

        # 2. Transactions List (Expenses Only)
        transactions = []

        # Expenses
        exps = (
            self.db.query(Expense).filter(func.date(Expense.date) == target_date).all()
        )
        for e in exps:
            transactions.append(
                {
                    "type": "expense",
                    "id": e.id,
                    "desc": e.description or "Expense",
                    "amt": e.amount,
                    "cat": e.category,
                    "time": e.date.strftime("%I:%M %p")
                    .replace("PM", "م")
                    .replace("AM", "ص"),
                }
            )

        # Salaries
        sals = (
            self.db.query(SalaryPayment)
            .filter(func.date(SalaryPayment.date) == target_date)
            .all()
        )
        for s in sals:
            emp_name = s.employee.name if s.employee else "Unknown"
            transactions.append(
                {
                    "type": "salary",
                    "id": s.id,
                    "desc": f"Salary - {emp_name}",
                    "amt": s.amount,
                    "cat": "Salary",
                    "time": s.date.strftime("%I:%M %p")
                    .replace("PM", "م")
                    .replace("AM", "ص"),
                }
            )

        return {
            "expenses": expenses,
            "salaries": salaries,
            "total_out": expenses + salaries,
            "transactions": transactions,
        }

    def get_dashboard_stats(self):
        # We imported Attendance at top level to avoid circular imports? 
        # Actually circular imports are usually models <-> repo. 
        # Models are in ..models, so it's fine.

        today = datetime.date.today()

        today_count = (
            self.db.query(Order).filter(func.date(Order.order_date) == today).count()
        )
        today_income = (
            self.db.query(func.sum(Order.paid_amount))
            .filter(func.date(Order.order_date) == today)
            .scalar()
            or 0
        )
        pending_count = self.db.query(Order).filter(Order.status == "pending").count()
        active_staff = (
            self.db.query(Attendance.emp_id)
            .filter(Attendance.date == today)
            .distinct()
            .count()
        )

        recent_orders = (
            self.db.query(Order).order_by(desc(Order.order_date)).limit(5).all()
        )

        return {
            "today_count": today_count,
            "today_income": today_income,
            "pending_count": pending_count,
            "active_staff": active_staff,
            "recent_orders": recent_orders,
        }

    def get_daily_expenses(self, target_date):
        """Returns list of expenses for a specific date."""
        return (
            self.db.query(Expense).filter(func.date(Expense.date) == target_date).all()
        )

    def get_monthly_summary(self, month, year):
        """
        Returns a summary for the month:
        {
            'total_income': 0,
            'total_expenses': 0,
            'net_profit': 0,
            'daily_stats': { day_int: {'income': 0, 'expense': 0}, ... }
        }
        """
        # 1. Income (Orders)
        orders = (
            self.db.query(
                func.date(Order.order_date).label("date"),
                func.sum(Order.paid_amount).label("total"),
            )
            .filter(
                extract("month", Order.order_date) == month,
                extract("year", Order.order_date) == year,
            )
            .group_by(func.date(Order.order_date))
            .all()
        )

        # 2. Expenses
        expenses = (
            self.db.query(
                func.date(Expense.date).label("date"),
                func.sum(Expense.amount).label("total"),
            )
            .filter(
                extract("month", Expense.date) == month,
                extract("year", Expense.date) == year,
            )
            .group_by(func.date(Expense.date))
            .all()
        )

        # 3. Salaries (Considered as expenses)
        salaries = (
            self.db.query(
                func.date(SalaryPayment.date).label("date"),
                func.sum(SalaryPayment.amount).label("total"),
            )
            .filter(
                extract("month", SalaryPayment.date) == month,
                extract("year", SalaryPayment.date) == year,
            )
            .group_by(func.date(SalaryPayment.date))
            .all()
        )

        stats = {}
        total_income = 0
        total_expenses = 0

        # Process Income
        for o in orders:
            # date might be string or date obj depending on driver
            d_str = str(o.date)
            # Ensure we handle different date formats if needed, but standard IS0 YYYY-MM-DD
            try:
                day = int(d_str.split("-")[2])
            except IndexError:
                continue # Skip if format weird

            if day not in stats:
                stats[day] = {"income": 0, "expense": 0}
            stats[day]["income"] += float(o.total or 0)
            total_income += float(o.total or 0)

        # Process Expenses
        for e in expenses:
            d_str = str(e.date)
            try:
                day = int(d_str.split("-")[2])
            except IndexError:
                continue

            if day not in stats:
                stats[day] = {"income": 0, "expense": 0}
            stats[day]["expense"] += float(e.total or 0)
            total_expenses += float(e.total or 0)

        # Process Salaries
        for s in salaries:
            d_str = str(s.date)
            try:
                day = int(d_str.split("-")[2])
            except IndexError:
                continue
                
            if day not in stats:
                stats[day] = {"income": 0, "expense": 0}
            stats[day]["expense"] += float(s.total or 0)
            total_expenses += float(s.total or 0)

        return {
            "total_income": total_income,
            "total_expenses": total_expenses,
            "net_profit": total_income - total_expenses,
            "daily_stats": stats,
        }
