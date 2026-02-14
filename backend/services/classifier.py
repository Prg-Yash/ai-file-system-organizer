"""AI-based file classification using embeddings and similarity."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from categories.predefined import CATEGORIES, IMAGE_CATEGORIES
from config import CONFIDENCE_THRESHOLD
from services.embedding_engine import (
    generate_text_embedding,
    generate_image_embedding,
    generate_clip_text_embedding,
)
from utils.logger import setup_logger
from utils.similarity import cosine_similarity


logger = setup_logger()

# Cache category embeddings (computed once on first use)
_category_embeddings: dict[str, np.ndarray] | None = None
_image_category_embeddings: dict[str, np.ndarray] | None = None


def _get_category_embeddings() -> dict[str, np.ndarray]:
    """Generate and cache embeddings for text categories."""
    global _category_embeddings
    if _category_embeddings is None:
        logger.info("Generating text category embeddings...")
        _category_embeddings = {
            name: generate_text_embedding(description)
            for name, description in CATEGORIES.items()
        }
        logger.info("Text category embeddings ready")
    return _category_embeddings


def _get_image_category_embeddings() -> dict[str, np.ndarray]:
    """Generate and cache CLIP embeddings for image categories.
    
    Each category has multiple prompt variations. We average them for robustness.
    """
    global _image_category_embeddings
    if _image_category_embeddings is None:
        logger.info("Generating CLIP image category embeddings...")
        _image_category_embeddings = {}
        
        for category, prompts in IMAGE_CATEGORIES.items():
            # Generate embedding for each prompt and average them
            prompt_embeddings = [generate_clip_text_embedding(prompt) for prompt in prompts]
            avg_embedding = np.mean(prompt_embeddings, axis=0)
            # Normalize the averaged embedding
            avg_embedding = avg_embedding / np.linalg.norm(avg_embedding)
            _image_category_embeddings[category] = avg_embedding
        
        logger.info("CLIP image category embeddings ready (%d categories)", len(_image_category_embeddings))
    return _image_category_embeddings


def classify_image(image_path: str) -> tuple[str, float]:
    """Classify an image using CLIP.
    
    Returns (category, confidence) where confidence is cosine similarity.
    """
    path = Path(image_path)
    logger.info("Classifying image with CLIP: %s", path.name)
    
    # Generate image embedding
    image_embedding = generate_image_embedding(path)
    
    # Get category embeddings
    category_embeddings = _get_image_category_embeddings()
    
    # Calculate similarity scores
    scores = {
        category: cosine_similarity(image_embedding, cat_embedding)
        for category, cat_embedding in category_embeddings.items()
    }
    
    # Log all scores
    logger.info("CLIP scores: %s", {k: f"{v:.2f}" for k, v in sorted(scores.items(), key=lambda x: x[1], reverse=True)})
    
    # Find best match
    best_category = max(scores, key=scores.get)
    confidence = scores[best_category]
    
    # For images, use a lower threshold since CLIP scores tend to be lower
    image_threshold = 0.15
    
    if confidence < image_threshold:
        logger.info("Low CLIP confidence (%.2f) for '%s', using 'Other' (threshold=%.2f)", confidence, best_category, image_threshold)
        return "Other", confidence
    
    logger.info("CLIP classified as '%s' with confidence %.2f", best_category, confidence)
    return best_category, confidence


def classify_content(content: str, filename: str = "") -> tuple[str, float]:
    """Classify using BOTH content and filename (hybrid approach).
    
    Uses cosine similarity between file embedding and category embeddings.
    Returns 'Uncategorized' if confidence is below threshold.
    """
    has_content = content and content.strip()
    has_filename = filename and filename.strip()
    
    if not has_content and not has_filename:
        return "Uncategorized", 0.0
    
    category_embeddings = _get_category_embeddings()
    
    # Strategy: Use filename when content is weak/empty
    if has_filename and not has_content:
        # Content is empty, rely purely on filename
        logger.info("Content empty, using filename for classification: '%s'", filename)
        file_embedding = generate_text_embedding(filename)
        weight_content = 0.0
        weight_filename = 1.0
    elif has_filename and has_content:
        # Both available: combine them (70% content, 30% filename)
        content_embedding = generate_text_embedding(content)
        filename_embedding = generate_text_embedding(filename)
        # Weighted average
        file_embedding = 0.7 * content_embedding + 0.3 * filename_embedding
        weight_content = 0.7
        weight_filename = 0.3
        logger.info("Using hybrid: 70%% content + 30%% filename")
    else:
        # Only content available
        file_embedding = generate_text_embedding(content)
        weight_content = 1.0
        weight_filename = 0.0
    
    # Compare to all category embeddings
    scores = {
        category: cosine_similarity(file_embedding, cat_embedding)
        for category, cat_embedding in category_embeddings.items()
    }
    
    # Log all scores for debugging
    logger.info("Similarity scores: %s", {k: f"{v:.2f}" for k, v in sorted(scores.items(), key=lambda x: x[1], reverse=True)})
    
    # Find best match
    best_category = max(scores, key=scores.get)
    confidence = scores[best_category]
    
    # Check confidence threshold
    if confidence < CONFIDENCE_THRESHOLD:
        logger.info("Low confidence (%.2f) for '%s', using 'Uncategorized' (threshold=%.2f)", confidence, best_category, CONFIDENCE_THRESHOLD)
        return "Uncategorized", confidence
    
    logger.info("Classified as '%s' with confidence %.2f", best_category, confidence)
    return best_category, confidence
