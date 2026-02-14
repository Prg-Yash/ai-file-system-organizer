"""File system watcher with storage integration."""

from __future__ import annotations

import time
from datetime import datetime
from pathlib import Path

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from config import MONITORED_FOLDER, OUTPUT_FOLDER
from models.file_metadata import FileMetadata, generate_file_hash, generate_file_id
from services.processor import process_file
from services.organizer import move_by_type
from services.classifier import classify_content, classify_image
from services.storage import init_storage, store_file, get_file_by_hash
from services.embedding_engine import generate_text_embedding, generate_image_embedding
from utils.logger import setup_logger


logger = setup_logger()


class FileCreatedHandler(FileSystemEventHandler):
	def __init__(self) -> None:
		self.output_root = Path(OUTPUT_FOLDER).resolve()

	def on_created(self, event) -> None:
		if event.is_directory:
			return

		file_path = Path(event.src_path).resolve()

		if str(file_path).startswith(str(self.output_root)):
			return

		if not _wait_for_file_ready(file_path):
			logger.info("File not ready yet: %s", file_path.name)
			return

		result = process_file(file_path)
		if result.get("status") == "ok":
			file_type = result.get("type", "")
			content = result.get("content", "")
			
			# Check for duplicates using file hash
			file_hash = generate_file_hash(file_path)
			existing = get_file_by_hash(file_hash)
			if existing:
				logger.info("Duplicate detected! Already processed as: %s", existing["filename"])
				return
			
			# Get file size before moving
			file_size = file_path.stat().st_size
			original_path = str(file_path)
			
			# Classify based on file type
			if file_type == "image":
				logger.info("Using CLIP for image classification...")
				category, confidence = classify_image(str(file_path))
				# Generate image embedding for storage
				embedding = generate_image_embedding(file_path)
			else:
				logger.info("Extracted content preview: %s", content[:200] if content else "(empty)")
				filename_text = file_path.stem
				category, confidence = classify_content(content, filename_text)
				# Generate text embedding for storage
				combined_text = f"{filename_text} {content}" if content else filename_text
				embedding = generate_text_embedding(combined_text)
			
			# Move file to category folder
			new_path = move_by_type(file_path, category)
			
			# Create metadata and store in database
			timestamp = datetime.now()
			file_id = generate_file_id(Path(original_path), timestamp)
			
			metadata = FileMetadata(
				id=file_id,
				filename=Path(original_path).name,
				original_path=original_path,
				new_path=str(new_path),
				category=category,
				confidence=confidence,
				file_type=file_type,
				file_size=file_size,
				file_hash=file_hash,
				timestamp=timestamp,
				content_preview=content[:500] if content else None,
			)
			
			# Store in SQLite + ChromaDB
			store_file(metadata, embedding, content)


def _wait_for_file_ready(file_path: Path, retries: int = 5, delay: float = 0.5) -> bool:
	"""Wait until file size stops changing before processing."""
	last_size = -1
	for _ in range(retries):
		try:
			size = file_path.stat().st_size
		except FileNotFoundError:
			return False

		if size == last_size:
			return True

		last_size = size
		time.sleep(delay)

	return False


def start_watcher() -> None:
	"""Start the watchdog observer."""
	# Initialize storage (SQLite + ChromaDB)
	init_storage()
	logger.info("Storage initialized (SQLite + ChromaDB)")
	
	monitored_path = Path(MONITORED_FOLDER).resolve()
	if not monitored_path.exists():
		raise FileNotFoundError(f"Monitored folder not found: {monitored_path}")

	handler = FileCreatedHandler()
	observer = Observer()
	observer.schedule(handler, str(monitored_path), recursive=False)
	observer.start()
	logger.info("Watching: %s", monitored_path)

	try:
		while True:
			time.sleep(1)
	except KeyboardInterrupt:
		logger.info("Stopping watcher...")
		observer.stop()

	observer.join()
