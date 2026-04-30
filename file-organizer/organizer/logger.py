import logging
import os
import sys

try:
    from rich.logging import RichHandler
    from rich.console import Console
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False


def setup_logger(log_file="logs/app.log"):
    """
    Setup logging configuration.
    Logs to both console (with rich if available) and a file.
    """
    # Create logs directory if it doesn't exist
    os.makedirs(os.path.dirname(log_file), exist_ok=True)

    logger = logging.getLogger("organizer")
    logger.setLevel(logging.INFO)

    # Avoid adding handlers multiple times if setup_logger is called again
    if not logger.handlers:
        # File handler
        file_handler = logging.FileHandler(log_file)
        file_formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)

        # Console handler
        if RICH_AVAILABLE:
            console_handler = RichHandler(rich_tracebacks=True, console=Console(stderr=True))
            console_formatter = logging.Formatter("%(message)s")
            console_handler.setFormatter(console_formatter)
        else:
            console_handler = logging.StreamHandler(sys.stdout)
            console_formatter = logging.Formatter("%(levelname)s: %(message)s")
            console_handler.setFormatter(console_formatter)
            
        logger.addHandler(console_handler)

    return logger

# Create a default logger instance
log = setup_logger()
