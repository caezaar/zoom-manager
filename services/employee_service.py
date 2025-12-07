class EmployeeService:
    def __init__(self, employee_repo):
        self.employee_repo = employee_repo

    def get_all_employees(self):
        return self.employee_repo.get_all_employees()

    def add_employee(self, name, rate, day_off):
        return self.employee_repo.add_employee(name, rate, day_off)

    def delete_employee(self, emp_id):
        return self.employee_repo.delete_employee(emp_id)

    def update_employee(self, emp_id, name, rate, day_off):
        return self.employee_repo.update_employee(emp_id, name, rate, day_off)

    def register_attendance(self, emp_id, daily_rate=0):
        return self.employee_repo.register_attendance(emp_id, daily_rate)

    def pay_employee(self, emp_id, amount):
        return self.employee_repo.pay_employee(emp_id, amount)

    def get_employee_attendance_history(self, emp_id):
        return self.employee_repo.get_employee_attendance_history(emp_id)

    def get_today_status(self, emp_id):
        return self.employee_repo.get_today_status(emp_id)
