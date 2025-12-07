from sqlalchemy.orm import Session
from ..models import SystemUser
from utils.logger import setup_logger
from .base_repo import log_db_activity
import bcrypt

logger = setup_logger("auth_repo")


class AuthRepository:
    def __init__(self, db: Session):
        self.db = db

    def login_user(self, username, password):
        user = self.db.query(SystemUser).filter(SystemUser.username == username).first()
        if user and user.password:
            try:
                # Check if password is hashed (starts with $2b$)
                if user.password.startswith("$2b$"):
                    if bcrypt.checkpw(
                        password.encode("utf-8"), user.password.encode("utf-8")
                    ):
                        return user
                else:
                    # Legacy plain text support REMOVED for security
                    logger.warning(
                        f"User {username} has insecure password format. Login denied."
                    )
                    return None
            except Exception as e:
                logger.error(f"Login error: {e}")
        return None

    def get_user_by_id(self, uid):
        return self.db.query(SystemUser).filter(SystemUser.id == uid).first()

    def get_system_users(self):
        return self.db.query(SystemUser).all()

    def create_system_user(self, username, password, perms):
        try:
            hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode(
                "utf-8"
            )
            user = SystemUser(username=username, password=hashed, permissions=perms)
            self.db.add(user)
            log_db_activity(
                self.db, "Admin", "CREATE_USER", f"Created user: {username}"
            )
            self.db.commit()
            return True
        except:
            self.db.rollback()
            return False

    def delete_system_user(self, user_id):
        if user_id == 1:
            return False
        try:
            self.db.query(SystemUser).filter(SystemUser.id == user_id).delete()
            log_db_activity(
                self.db, "Admin", "DELETE_USER", f"Deleted user ID: {user_id}"
            )
            self.db.commit()
            return True
        except:
            self.db.rollback()
            return False

    def update_system_user(self, uid, pwd, perms):
        try:
            user = self.db.query(SystemUser).filter(SystemUser.id == uid).first()
            if user:
                hashed = bcrypt.hashpw(pwd.encode("utf-8"), bcrypt.gensalt()).decode(
                    "utf-8"
                )
                user.password = hashed
                user.permissions = perms
                self.db.commit()
                return True
            return False
        except:
            self.db.rollback()
            return False

    def update_user_profile(self, uid, pwd, avatar_path):
        try:
            user = self.db.query(SystemUser).filter(SystemUser.id == uid).first()
            if user:
                if pwd:
                    hashed = bcrypt.hashpw(
                        pwd.encode("utf-8"), bcrypt.gensalt()
                    ).decode("utf-8")
                    user.password = hashed
                if avatar_path:
                    user.profile_picture = avatar_path
                self.db.commit()
                return True
            return False
        except Exception as e:
            logger.error(f"Error updating profile: {e}")
            self.db.rollback()
            return False

    def verify_password(self, uid, pwd):
        user = self.db.query(SystemUser).filter(SystemUser.id == uid).first()
        if user and user.password:
            if user.password.startswith("$2b$"):
                return bcrypt.checkpw(
                    pwd.encode("utf-8"), user.password.encode("utf-8")
                )
            else:
                return user.password == pwd
        return False
