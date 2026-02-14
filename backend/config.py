"""Basic configuration for Phase 1."""

from pathlib import Path
import os


# Change these two paths to your own folders.
MONITORED_FOLDER = r"C:\Users\YASH\Downloads"
OUTPUT_FOLDER = r"C:\Users\YASH\Documents\Organized"

# Database paths
DATA_FOLDER = Path(__file__).parent / "data"
SQLITE_DB_PATH = DATA_FOLDER / "file_organizer.db"
CHROMA_DB_PATH = DATA_FOLDER / "chroma_db"

# How confident the classifier must be to auto-place a file.
CONFIDENCE_THRESHOLD = 0.2

# Skip files larger than this size (in MB) during Phase 1.
MAX_FILE_SIZE_MB = 100

# File types we will try to parse in Phase 1.
SUPPORTED_EXTENSIONS = {
	".pdf",
	".txt",
	".docx",
	".jpg",
	".jpeg",
	".png",
}


def get_monitored_path() -> Path:
	"""Return the monitored folder as a Path object."""
	return Path(MONITORED_FOLDER)


def get_output_path() -> Path:
	"""Return the output folder as a Path object."""
	return Path(OUTPUT_FOLDER)
