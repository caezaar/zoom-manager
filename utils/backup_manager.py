import shutil
import os
import datetime
import threading
import json
import pandas as pd
from sqlalchemy.orm import Session
from database.models import (
    Order,
    OrderItem,
    Expense,
    Attendance,
    Employee,
    Service,
    SystemUser,
)

from utils.logger import setup_logger


class BackupManager:
    def __init__(
        self,
        db_path="studio.db",
        backup_dir="backups",
        credentials_file="credentials.json",
    ):
        self.db_path = db_path
        self.backup_dir = backup_dir
        self.credentials_file = credentials_file
        self.logger = setup_logger("BackupManager")

        if not os.path.exists(self.backup_dir):
            os.makedirs(self.backup_dir)

    def create_local_backup(self):
        """Creates a timestamped copy of the database file."""
        try:
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            backup_name = f"backup_{timestamp}.db"
            backup_path = os.path.join(self.backup_dir, backup_name)
            shutil.copy2(self.db_path, backup_path)
            self.logger.info(f"Backup created: {backup_name}")
            return True, f"تم إنشاء نسخة احتياطية: {backup_name}"
        except Exception as e:
            self.logger.error(f"Backup failed: {e}")
            return False, str(e)

    def _get_user_credentials(self):
        """Handles OAuth2 User Login and Token Management."""
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        import os
        from services.storage.service import StorageService

        SCOPES = [
            "https://www.googleapis.com/auth/drive",
            "https://www.googleapis.com/auth/spreadsheets",
        ]

        creds = None
        storage = StorageService()

        # Load token from AppData
        token_data = storage.load_custom_data("Auth", "token.json")
        if token_data:
            try:
                creds = Credentials.from_authorized_user_info(token_data, SCOPES)
            except ValueError:
                creds = None  # Invalid token data

        # If there are no (valid) credentials available, let the user log in.
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except:
                    # If refresh fails, force re-login
                    storage.delete_custom_data("Auth", "token.json")
                    return self._get_user_credentials()
            else:
                if not os.path.exists("client_secret.json"):
                    raise Exception(
                        "ملف client_secret.json غير موجود! يرجى وضعه في مجلد البرنامج."
                    )

                flow = InstalledAppFlow.from_client_secrets_file(
                    "client_secret.json", SCOPES
                )
                creds = flow.run_local_server(port=0)

            # Save the credentials for the next run
            token_data = json.loads(creds.to_json())
            storage.save_custom_data("Auth", "token.json", token_data)

        return creds

    def _get_drive_service(self):
        """Authenticates and returns the Drive service and GSpread client using OAuth2."""
        try:
            import gspread
            from googleapiclient.discovery import build

            creds = self._get_user_credentials()
            client = gspread.authorize(creds)
            drive_service = build("drive", "v3", credentials=creds)

            return client, drive_service
        except Exception as e:
            raise Exception(f"Authentication Failed: {str(e)}")

    def _get_or_create_folder(self, drive_service, folder_name, parent_id=None):
        """Finds or creates a folder in Google Drive."""
        query = f"mimeType='application/vnd.google-apps.folder' and name='{folder_name}' and trashed=false"
        if parent_id:
            query += f" and '{parent_id}' in parents"

        results = (
            drive_service.files().list(q=query, fields="files(id, name)").execute()
        )
        files = results.get("files", [])

        if files:
            return files[0]["id"]
        else:
            file_metadata = {
                "name": folder_name,
                "mimeType": "application/vnd.google-apps.folder",
            }
            if parent_id:
                file_metadata["parents"] = [parent_id]

            folder = (
                drive_service.files().create(body=file_metadata, fields="id").execute()
            )
            return folder.get("id")

    def _get_or_create_sheet(self, drive_service, client, title, parent_id):
        """Finds or creates a Google Sheet inside a specific folder."""
        # Check if file exists
        query = f"mimeType='application/vnd.google-apps.spreadsheet' and name='{title}' and '{parent_id}' in parents and trashed=false"
        results = (
            drive_service.files().list(q=query, fields="files(id, name)").execute()
        )
        files = results.get("files", [])

        if files:
            return client.open_by_key(files[0]["id"])
        else:
            # Create new sheet
            # gspread creates in root, so we use Drive API to create in folder directly
            file_metadata = {
                "name": title,
                "mimeType": "application/vnd.google-apps.spreadsheet",
                "parents": [parent_id],
            }
            file = (
                drive_service.files().create(body=file_metadata, fields="id").execute()
            )
            return client.open_by_key(file.get("id"))

    def sync_daily_backup(self, db_session: Session):
        """
        Executes the Granular Backup Strategy:
        ZoomManagerBackup > Year > Month > Day > [Modules]
        """
        # OAuth2 doesn't need credentials.json check here, it handles it in _get_user_credentials
        pass

        try:
            client, drive_service = self._get_drive_service()

            # 1. Folder Structure
            now = datetime.datetime.now()
            year_str = now.strftime("%Y")
            month_str = now.strftime("%B")  # Full month name
            day_str = now.strftime("%d")

            import time

            # --- OAUTH2 LOGIC ---
            # With OAuth2, we are the user, so we can just find or create the folder in Root.
            root_id = self._get_or_create_folder(drive_service, "ZoomManagerBackup")
            # --------------------

            year_id = self._get_or_create_folder(drive_service, year_str, root_id)
            time.sleep(0.5)
            month_id = self._get_or_create_folder(drive_service, month_str, year_id)
            time.sleep(0.5)
            day_id = self._get_or_create_folder(drive_service, day_str, month_id)
            time.sleep(0.5)

            # 2. Module 1: Transactions (Orders)
            sh_trans = self._get_or_create_sheet(
                drive_service, client, "Transactions", day_id
            )
            orders = db_session.query(Order).all()
            rows = [
                [
                    "ID",
                    "Client",
                    "Phone",
                    "Date",
                    "Total",
                    "Paid",
                    "Remaining",
                    "Status",
                ]
            ]
            for o in orders:
                rows.append(
                    [
                        o.id,
                        o.client_name,
                        o.phone,
                        str(o.order_date),
                        o.total_price,
                        o.paid_amount,
                        o.remaining_amount,
                        o.status,
                    ]
                )
            sh_trans.sheet1.clear()
            sh_trans.sheet1.update(rows)
            time.sleep(1)

            # 3. Module 2: Employees
            sh_emp = self._get_or_create_sheet(
                drive_service, client, "Employees", day_id
            )
            employees = db_session.query(Employee).all()
            rows = [["ID", "Name", "Daily Rate", "Balance", "Day Off"]]
            for e in employees:
                rows.append(
                    [e.id, e.name, e.daily_rate, e.current_balance, e.weekly_day_off]
                )
            sh_emp.sheet1.clear()
            sh_emp.sheet1.update(rows)
            time.sleep(1)

            # 4. Module 3: Finance (Expenses)
            sh_fin = self._get_or_create_sheet(drive_service, client, "Finance", day_id)
            expenses = db_session.query(Expense).all()
            rows = [["ID", "Category", "Amount", "Description", "Date"]]
            for e in expenses:
                rows.append([e.id, e.category, e.amount, e.description, str(e.date)])
            sh_fin.sheet1.clear()
            sh_fin.sheet1.update(rows)
            time.sleep(1)

            # 5. Module 4: Settings (Users & Services)
            sh_set = self._get_or_create_sheet(
                drive_service, client, "Settings", day_id
            )

            # Worksheet: Users
            try:
                ws_users = sh_set.worksheet("Users")
            except:
                ws_users = sh_set.add_worksheet("Users", 100, 5)
            users = db_session.query(SystemUser).all()
            u_rows = [["ID", "Username", "Permissions"]]
            for u in users:
                u_rows.append([u.id, u.username, u.permissions])
            ws_users.clear()
            ws_users.update(u_rows)

            # Worksheet: Services
            try:
                ws_srv = sh_set.worksheet("Services")
            except:
                ws_srv = sh_set.add_worksheet("Services", 100, 5)
            services = db_session.query(Service).all()
            s_rows = [["ID", "Name", "Price", "Category"]]
            for s in services:
                s_rows.append([s.id, s.name, s.price, s.category])
            ws_srv.clear()
            ws_srv.update(s_rows)

            return True, f"تم النسخ بنجاح في مجلد: {year_str}/{month_str}/{day_str}"

        except Exception as e:
            # Log error to file for debugging
            self.logger.error(f"Cloud Backup Error: {str(e)}")
            return False, f"خطأ في النسخ السحابي: {str(e)}"

    def run_auto_backup(self, db_session):
        """Runs backup and sync in a background thread."""

        def task():
            self.create_local_backup()
            # self.sync_daily_backup(db_session)
            pass

        t = threading.Thread(target=task)
        t.start()

        t = threading.Thread(target=task)
        t.start()

    def get_drive_children(self, folder_id=None):
        """Returns a list of children (folders/files) for a given Drive folder ID."""
        try:
            client, drive_service = self._get_drive_service()

            if not folder_id:
                # Find Root "ZoomManagerBackup"
                # Smart Discovery: List ALL folders with this name, try to access them, pick the working one.
                query = "mimeType='application/vnd.google-apps.folder' and name='ZoomManagerBackup' and trashed=false"
                results = (
                    drive_service.files()
                    .list(q=query, fields="files(id, name, owners)")
                    .execute()
                )
                files = results.get("files", [])

                if not files:
                    return []

                # Try to find one we can access
                accessible_folder_id = None
                for f in files:
                    try:
                        # Test access by listing children (limit 1)
                        test_q = f"'{f['id']}' in parents and trashed=false"
                        drive_service.files().list(q=test_q, pageSize=1).execute()
                        accessible_folder_id = f["id"]
                        break
                    except:
                        continue

                if accessible_folder_id:
                    folder_id = accessible_folder_id
                else:
                    # If none accessible, just return the first one (will likely fail later, but we tried)
                    folder_id = files[0]["id"]

            query = f"'{folder_id}' in parents and trashed=false"
            results = (
                drive_service.files()
                .list(q=query, fields="files(id, name, mimeType, size, createdTime)")
                .execute()
            )

            items = []
            for f in results.get("files", []):
                is_folder = f["mimeType"] == "application/vnd.google-apps.folder"
                items.append(
                    {
                        "id": f["id"],
                        "name": f["name"],
                        "type": "folder" if is_folder else "file",
                        "size": f.get("size", 0),
                        "created": f.get("createdTime"),
                    }
                )
            return items
        except Exception as e:
            if "403" in str(e):
                # Permission Error
                return [
                    {
                        "id": "error",
                        "name": "خطأ في الصلاحيات: يرجى التأكد من مشاركة المجلد مع حساب الخدمة.",
                        "type": "error",
                    }
                ]
            print(f"Drive Error: {e}")
            return []

    def scan_legacy_backup(self):
        """Checks for the old 'ZoomManager_Report' file."""
        try:
            client, drive_service = self._get_drive_service()
            query = "mimeType='application/vnd.google-apps.spreadsheet' and name='ZoomManager_Report' and trashed=false"
            results = (
                drive_service.files()
                .list(q=query, fields="files(id, name, createdTime)")
                .execute()
            )
            files = results.get("files", [])
            if files:
                return files[0]
            return None
        except:
            return None

    def restore_legacy_backup(self, db_session: Session, file_id):
        """Restores from the old single-file format."""
        try:
            client, drive_service = self._get_drive_service()

            # Download as Excel
            request = drive_service.files().export_media(
                fileId=file_id,
                mimeType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            response = request.execute()
            temp_path = os.path.join(self.backup_dir, "temp_legacy.xlsx")
            with open(temp_path, "wb") as f:
                f.write(response)

            # Read Sheets
            # Old format had: "سجل المعاملات", "المصروفات", "الحضور والانصراف", "الموظفين", "الخدمات"

            # 1. Orders
            try:
                df = pd.read_excel(temp_path, sheet_name="سجل المعاملات")
                db_session.query(OrderItem).delete()
                db_session.query(Order).delete()
                for _, row in df.iterrows():
                    if str(row.iloc[0]) == "رقم الإيصال":
                        continue
                    o = Order(
                        id=row.iloc[0],
                        client_name=row.iloc[1],
                        phone=str(row.iloc[2]),
                        order_date=pd.to_datetime(row.iloc[3]),
                        total_price=float(row.iloc[4]),
                        paid_amount=float(row.iloc[5]),
                        remaining_amount=float(row.iloc[6]),
                        status=(
                            "delivered" if row.iloc[7] == "تم التسليم" else "pending"
                        ),
                    )
                    db_session.add(o)
            except Exception as e:
                print(f"Legacy Orders Error: {e}")

            # 2. Expenses
            try:
                df = pd.read_excel(temp_path, sheet_name="المصروفات")
                db_session.query(Expense).delete()
                for _, row in df.iterrows():
                    if str(row.iloc[0]) == "م":
                        continue
                    e = Expense(
                        category=row.iloc[1],
                        amount=float(row.iloc[2]),
                        description=row.iloc[3],
                        date=pd.to_datetime(row.iloc[4]),
                    )
                    db_session.add(e)
            except:
                pass

            # 3. Employees
            try:
                df = pd.read_excel(temp_path, sheet_name="الموظفين")
                db_session.query(Employee).delete()
                for _, row in df.iterrows():
                    if str(row.iloc[0]) == "م":
                        continue
                    e = Employee(
                        id=row.iloc[0],
                        name=row.iloc[1],
                        daily_rate=float(row.iloc[2]),
                        current_balance=float(row.iloc[3]),
                        weekly_day_off=row.iloc[4],
                    )
                    db_session.add(e)
            except:
                pass

            db_session.commit()
            return True, "تم استعادة النسخة القديمة بنجاح."
        except Exception as e:
            return False, f"فشل استعادة النسخة القديمة: {e}"

    def restore_from_drive(self, db_session: Session, day_folder_id, modules):
        """
        Restores selected modules from a specific Drive folder (Day).
        modules: list of strings ['Transactions', 'Employees', 'Finance', 'Settings']
        """
        try:
            client, drive_service = self._get_drive_service()

            # 1. List files in the day folder
            children = self.get_drive_children(day_folder_id)
            files_map = {f["name"]: f["id"] for f in children if f["type"] == "file"}

            restored_count = 0

            # Helper to download and read Excel
            def read_excel_from_drive(file_name):
                file_id = files_map.get(file_name)
                if not file_id:
                    return None

                # Export as Excel (if it's a Google Sheet)
                request = drive_service.files().export_media(
                    fileId=file_id,
                    mimeType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
                response = request.execute()

                temp_path = os.path.join(self.backup_dir, f"temp_{file_name}.xlsx")
                with open(temp_path, "wb") as f:
                    f.write(response)

                return pd.read_excel(temp_path)

            # --- Module: Transactions ---
            if "Transactions" in modules:
                df = read_excel_from_drive("Transactions")
                if df is not None and not df.empty:
                    # Wipe Data
                    db_session.query(OrderItem).delete()
                    db_session.query(Order).delete()

                    # Insert Data
                    for _, row in df.iterrows():
                        # Skip header if pandas read it as data (usually it handles it)
                        if row["ID"] == "ID":
                            continue

                        o = Order(
                            id=row["ID"],
                            client_name=row["Client"],
                            phone=str(row["Phone"]),
                            order_date=pd.to_datetime(row["Date"]),
                            total_price=float(row["Total"]),
                            paid_amount=float(row["Paid"]),
                            remaining_amount=float(row["Remaining"]),
                            status=row["Status"],
                        )
                        db_session.add(o)
                    restored_count += 1
                else:
                    print("Skipping Transactions restore: DataFrame is empty or None")

            # --- Module: Employees ---
            if "Employees" in modules:
                df = read_excel_from_drive("Employees")
                if df is not None and not df.empty:
                    db_session.query(Attendance).delete()
                    db_session.query(Employee).delete()

                    for _, row in df.iterrows():
                        if row["ID"] == "ID":
                            continue
                        e = Employee(
                            id=row["ID"],
                            name=row["Name"],
                            daily_rate=float(row["Daily Rate"]),
                            current_balance=float(row["Balance"]),
                            weekly_day_off=row["Day Off"],
                        )
                        db_session.add(e)
                    restored_count += 1
                else:
                    print("Skipping Employees restore: DataFrame is empty or None")

            # --- Module: Finance ---
            if "Finance" in modules:
                df = read_excel_from_drive("Finance")
                if df is not None and not df.empty:
                    db_session.query(Expense).delete()

                    for _, row in df.iterrows():
                        if row["ID"] == "ID":
                            continue
                        e = Expense(
                            id=row["ID"],
                            category=row["Category"],
                            amount=float(row["Amount"]),
                            description=row["Description"],
                            date=pd.to_datetime(row["Date"]),
                        )
                        db_session.add(e)
                    restored_count += 1
                else:
                    print("Skipping Finance restore: DataFrame is empty or None")

            # --- Module: Settings ---
            if "Settings" in modules:
                df = read_excel_from_drive("Settings")
                if df is not None:
                    # Users (Be careful not to lock out admin if file is empty)
                    # For safety, we might want to ensure at least one admin exists
                    db_session.query(SystemUser).delete()
                    # We need to handle multiple sheets here (Users, Services)
                    # But read_excel reads first sheet by default.
                    # We need to specify sheet_name.

                    # Re-download for specific sheets
                    file_id = files_map.get("Settings")
                    if file_id:
                        request = drive_service.files().export_media(
                            fileId=file_id,
                            mimeType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        )
                        response = request.execute()
                        temp_path = os.path.join(self.backup_dir, "temp_Settings.xlsx")
                        with open(temp_path, "wb") as f:
                            f.write(response)

                        # Users
                        try:
                            df_u = pd.read_excel(temp_path, sheet_name="Users")
                            for _, row in df_u.iterrows():
                                if row["ID"] == "ID":
                                    continue
                                u = SystemUser(
                                    id=row["ID"],
                                    username=row["Username"],
                                    password_hash="admin123",  # Reset password for safety or store hash in backup?
                                    # Storing hash is better but for now let's reset to default or keep it simple
                                    # Ideally backup should have hash.
                                    permissions=row["Permissions"],
                                )
                                # If we had hash in backup, use it.
                                # For now, let's assume we didn't backup hash (security risk in Excel).
                                # So we reset to 'admin123' or '123456'
                                u.set_password("123456")
                                db_session.add(u)
                        except:
                            pass

                        # Services
                        try:
                            df_s = pd.read_excel(temp_path, sheet_name="Services")
                            db_session.query(Service).delete()
                            for _, row in df_s.iterrows():
                                if row["ID"] == "ID":
                                    continue
                                s = Service(
                                    id=row["ID"],
                                    name=row["Name"],
                                    price=float(row["Price"]),
                                    category=row["Category"],
                                )
                                db_session.add(s)
                        except:
                            pass

                    restored_count += 1

            db_session.commit()
            return True, f"تم استعادة {restored_count} أقسام بنجاح."

        except Exception as e:
            db_session.rollback()
            return False, f"فشل الاستعادة: {str(e)}"
        thread.start()
