import logging
from pathlib import Path

# Get the project folder
BASE_DIR = Path(__file__).resolve().parent

# Get the log file location
LOG_FILE = BASE_DIR / "logs" / "import.log"

# Create a logger
logger = logging.getLogger("student_import")

# Set logging level
logger.setLevel(logging.INFO)

# Create a file handler
file_handler = logging.FileHandler(
    LOG_FILE,
    encoding="utf-8"
)

# Define log message format
formatter = logging.Formatter(
    "%(asctime)s - %(levelname)s - %(message)s"
)

# Apply format to file handler
file_handler.setFormatter(formatter)

# Attach handler to logger
if not logger.handlers:
    logger.addHandler(file_handler)