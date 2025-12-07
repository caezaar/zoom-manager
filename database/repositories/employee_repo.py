from sqlalchemy.orm import Session
from ..models import Employee, Attendance, SalaryPayment
from ..core import BaseRepository
from .base_repo import log_db_activity
import datetime
from decimal import Decimal
from utils.logger import setup_logger

logger = setup_logger("employee_repo")


class EmployeeRepository(BaseRepository[Employee]):
    def __init__(self, db: Session):
        super().__init__(db, Employee)

    def get_all_employees(self):
        return self.get_all()

    def add_employee(self, name, rate, day_off):
        try:
            emp = Employee(name=name, daily_rate=rate, weekly_day_off=day_off)
            self.add(emp)
            return True
        except Exception:
            return False

    def delete_employee(self, emp_id):
        return self.delete(emp_id)

    def update_employee(self, emp_id, name, rate, day_off):
        return bool(
            self.update(
                emp_id,
                name=name,
                daily_rate=rate,
                weekly_day_off=day_off
            )
        )

    def register_attendance(self, emp_id, daily_rate=0):
        # Using self.db directly as this is complex logic specific to this repo
        today = datetime.date.today()
        if (
            self.db.query(Attendance)
            .filter(Attendance.emp_id == emp_id, Attendance.date == today)
            .first()
        ):
            return False, "مسجل مسبقاً"

        try:
            now = (
                datetime.datetime.now()
                .strftime("%I:%M %p")
                .replace("PM", "م")
                .replace("AM", "ص")
            )
            att = Attendance(emp_id=emp_id, date=today, time=now, status="present")
            self.db.add(att)

            emp = self.get_by_id(emp_id)
            if emp:
                # Ensure daily_rate is Decimal
                rate = Decimal(str(daily_rate)) if daily_rate else emp.daily_rate
                emp.current_balance += rate

            log_db_activity(
                self.db,
                "System",
                "ATTENDANCE",
                f"Registered attendance for Emp {emp_id}",
            )
            self.db.commit()
            return True, now
        except Exception as e:
            self.db.rollback()
            return False, str(e)

    def pay_employee(self, emp_id, amount):
        try:
            amount = Decimal(str(amount))
            emp = self.get_by_id(emp_id)
            if emp:
                emp.current_balance -= amount
                payment = SalaryPayment(emp_id=emp_id, amount=amount, notes="سحب نقدي")
                self.db.add(payment)
                log_db_activity(
                    self.db, "System", "PAYMENT", f"Paid {amount} to Emp {emp_id}"
                )
                self.db.commit()
                return True
            return False
        except Exception as e:
            logger.error(f"Error in pay_employee: {e}")
            self.db.rollback()
            return False

    def get_employee_attendance_history(self, emp_id):
        return (
            self.db.query(Attendance)
            .filter(Attendance.emp_id == emp_id)
            .order_by(Attendance.date.desc())
            .all()
        )

    def get_today_status(self, emp_id):
        """Returns (True, time_str) if present today, else (False, None)"""
        today = datetime.date.today()
        att = (
            self.db.query(Attendance)
            .filter(Attendance.emp_id == emp_id, Attendance.date == today)
            .first()
        )
        if att:
            return True, att.time
        return False, None
