from sqlalchemy.orm import Session
from ..models import Shortcut, ActivityLog, AppConfig
from ..core import BaseRepository
from utils.logger import setup_logger

logger = setup_logger("settings_repo")


class SettingsRepository(BaseRepository[AppConfig]):
    def __init__(self, db: Session):
        super().__init__(db, AppConfig)

    def get_shortcuts(self):
        shortcuts = self.db.query(Shortcut).all()
        return {s.action: s.key_bind for s in shortcuts}

    def get_activity_logs(self, limit=100):
        try:
            return (
                self.db.query(ActivityLog)
                .order_by(ActivityLog.timestamp.desc())
                .limit(limit)
                .all()
            )
        except Exception as e:
            logger.error(f"Error fetching logs: {e}")
            return []

    def log_activity(self, user_name, action_type, details):
        try:
            log = ActivityLog(
                user_name=user_name, action_type=action_type, details=details
            )
            self.db.add(log)
            self.db.commit()
        except:
            pass

    def clear_activity_logs(self):
        try:
            self.db.query(ActivityLog).delete()
            self.db.commit()
            return True
        except Exception as e:
            logger.error(f"Error clearing logs: {e}")
            self.db.rollback()
            return False

    def update_shortcut(self, action, key_bind):
        try:
            shortcut = self.db.query(Shortcut).filter(Shortcut.action == action).first()
            if shortcut:
                shortcut.key_bind = key_bind
            else:
                # Create if not exists (though init_db should handle defaults)
                shortcut = Shortcut(action=action, key_bind=key_bind)
                self.db.add(shortcut)
            self.db.commit()
            return True
        except Exception as e:
            logger.error(f"Error updating shortcut: {e}")
            self.db.rollback()
            return False

    def get_setting(self, key, default=None):
        try:
            config = self.get_by_id(key)
            return config.value if config else default
        except Exception as e:
            logger.error(f"Error getting setting {key}: {e}")
            return default

    def update_setting(self, key, value):
        try:
            val_str = str(value)
            if self.update(key, value=val_str):
                return True
            self.add(AppConfig(key=key, value=val_str))
            return True
        except Exception as e:
            logger.error(f"Error updating setting {key}: {e}")
            return False
