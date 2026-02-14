"""MVP entry point for Phase 1."""

from services.watcher import start_watcher
from utils.logger import setup_logger


def main() -> None:
	setup_logger()
	start_watcher()


if __name__ == "__main__":
	main()
