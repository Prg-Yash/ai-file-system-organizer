"""File processing and basic content extraction for Phase 1."""

from __future__ import annotations

from pathlib import Path

import fitz
from docx import Document
from PIL import Image

from config import MAX_FILE_SIZE_MB, SUPPORTED_EXTENSIONS
from utils.logger import setup_logger


logger = setup_logger()


def detect_file_type(file_path: Path) -> str:
	"""Return a simple file type label based on extension."""
	ext = file_path.suffix.lower()
	if ext == ".pdf":
		return "pdf"
	if ext == ".docx":
		return "docx"
	if ext == ".txt":
		return "txt"
	if ext in {".jpg", ".jpeg", ".png"}:
		return "image"
	return "unknown"


def _is_supported(file_path: Path) -> bool:
	return file_path.suffix.lower() in SUPPORTED_EXTENSIONS


def _is_too_large(file_path: Path) -> bool:
	max_bytes = MAX_FILE_SIZE_MB * 1024 * 1024
	return file_path.stat().st_size > max_bytes


def extract_text_from_pdf(file_path: Path) -> str:
	doc = fitz.open(str(file_path))
	try:
		return " ".join(page.get_text() for page in doc)
	finally:
		doc.close()


def extract_text_from_docx(file_path: Path) -> str:
	doc = Document(str(file_path))
	return " ".join(para.text for para in doc.paragraphs)


def extract_text_from_txt(file_path: Path) -> str:
	return file_path.read_text(encoding="utf-8", errors="ignore")


def extract_image_stub(file_path: Path) -> str:
	"""Validate image is readable, return empty string (CLIP handles embedding)."""
	with Image.open(str(file_path)) as img:
		# Just verify it's a valid image
		img.verify()
	return ""  # Empty content - CLIP will process the image directly


def process_file(file_path: Path) -> dict:
	"""Process a file and return basic extracted content info."""
	if not _is_supported(file_path):
		logger.info("Skipped unsupported file: %s", file_path.name)
		return {"status": "skipped", "reason": "unsupported"}

	if _is_too_large(file_path):
		logger.info("Skipped large file: %s", file_path.name)
		return {"status": "skipped", "reason": "too_large"}

	file_type = detect_file_type(file_path)
	try:
		if file_type == "pdf":
			content = extract_text_from_pdf(file_path)
		elif file_type == "docx":
			content = extract_text_from_docx(file_path)
		elif file_type == "txt":
			content = extract_text_from_txt(file_path)
		elif file_type == "image":
			content = extract_image_stub(file_path)
		else:
			logger.info("Unknown file type: %s", file_path.name)
			return {"status": "skipped", "reason": "unknown_type"}

		logger.info("Processed %s (%s)", file_path.name, file_type)
		return {"status": "ok", "type": file_type, "content": content, "path": str(file_path)}
	except Exception as exc:
		logger.error("Failed to process %s: %s", file_path.name, exc)
		return {"status": "error", "reason": str(exc)}
