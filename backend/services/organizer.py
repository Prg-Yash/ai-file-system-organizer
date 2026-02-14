"""Move files into simple folders by detected type (Phase 1)."""

from __future__ import annotations

from pathlib import Path
import shutil

from config import OUTPUT_FOLDER
from utils.logger import setup_logger


logger = setup_logger()


def move_by_type(file_path: Path, file_type: str) -> Path:
	"""Move a file into OUTPUT_FOLDER/<type>/ with de-duplication."""
	output_root = Path(OUTPUT_FOLDER).resolve()
	category_folder = output_root / file_type
	category_folder.mkdir(parents=True, exist_ok=True)

	destination = category_folder / file_path.name
	if destination.exists():
		destination = _unique_path(destination)

	shutil.move(str(file_path), str(destination))
	logger.info("Moved %s -> %s", file_path.name, destination)
	return destination


def _unique_path(target: Path) -> Path:
	"""Return a non-colliding path by adding _1, _2, ..."""
	base = target.stem
	suffix = target.suffix
	parent = target.parent
	counter = 1
	while True:
		candidate = parent / f"{base}_{counter}{suffix}"
		if not candidate.exists():
			return candidate
		counter += 1
