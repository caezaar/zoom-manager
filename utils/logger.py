import logging
import os
from logging.handlers import RotatingFileHandler


def setup_logger(name="app"):
    # 1. Configure the root 'app' logger if not already configured
    app_logger = logging.getLogger("app")
    app_logger.setLevel(logging.DEBUG)

    if not app_logger.handlers:
        # Create logs directory if not exists
        log_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs"
        )
        os.makedirs(log_dir, exist_ok=True)

        # File Handler
        file_handler = RotatingFileHandler(
            os.path.join(log_dir, "app.log"),
            maxBytes=1024 * 1024,
            backupCount=5,
            encoding="utf-8",
        )
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )
        file_handler.setFormatter(file_formatter)

        # Console Handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter("%(levelname)s: %(message)s")
        console_handler.setFormatter(console_formatter)

        app_logger.addHandler(file_handler)
        app_logger.addHandler(console_handler)
        
        # Prevent propagation to root logger to avoid double logging if root has handlers
        app_logger.propagate = False

    # 2. Return the requested logger
    if name == "app":
        return app_logger
    else:
        # If a specific name is requested, return a logger that propagates to 'app'
        # We ensure it's a child of 'app' so it uses 'app's handlers
        
        # Check if it's already prefixed
        if name.startswith("app."):
            logger_name = name
        else:
            logger_name = f"app.{name}"
            
        child_logger = logging.getLogger(logger_name)
        # Child loggers propagate by default, so they will send events to 'app' logger
        return child_logger
