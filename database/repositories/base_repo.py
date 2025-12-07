from sqlalchemy.orm import Session
from ..models import ActivityLog
from utils.logger import setup_logger

logger = setup_logger("repositories")


def log_db_activity(db: Session, user_name: str, action_type: str, details: str):
    """Helper to log activities to the database."""
    try:
        log = ActivityLog(user_name=user_name, action_type=action_type, details=details)
        db.add(log)
        # We don't commit here to allow the caller to commit as part of their transaction
    except Exception as e:
        logger.error(f"Failed to log activity: {e}")
