"""Generate embeddings using sentence-transformers and CLIP."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import torch
from PIL import Image
from sentence_transformers import SentenceTransformer
import open_clip

from utils.logger import setup_logger


logger = setup_logger()

# Global model instances (loaded once)
_text_model = None
_clip_model = None
_clip_preprocess = None
_clip_tokenizer = None


def get_text_model() -> SentenceTransformer:
    """Load or return cached sentence-transformers model for text."""
    global _text_model
    if _text_model is None:
        logger.info("Loading text embedding model...")
        _text_model = SentenceTransformer("all-MiniLM-L6-v2")
        logger.info("Text embedding model loaded")
    return _text_model


def get_clip_model():
    """Load or return cached CLIP model for images."""
    global _clip_model, _clip_preprocess, _clip_tokenizer
    if _clip_model is None:
        logger.info("Loading CLIP model (this may take a minute)...")
        # Use ViT-B-32 - good balance of speed and accuracy
        _clip_model, _, _clip_preprocess = open_clip.create_model_and_transforms(
            "ViT-B-32", pretrained="laion2b_s34b_b79k"
        )
        _clip_tokenizer = open_clip.get_tokenizer("ViT-B-32")
        _clip_model.eval()  # Set to evaluation mode
        logger.info("CLIP model loaded successfully")
    return _clip_model, _clip_preprocess, _clip_tokenizer


def generate_text_embedding(text: str) -> np.ndarray:
    """Convert text into a 384-dimensional embedding vector."""
    if not text or not text.strip():
        return np.zeros(384)
    
    model = get_text_model()
    embedding = model.encode(text, convert_to_numpy=True)
    return embedding


def generate_image_embedding(image_path: Path) -> np.ndarray:
    """Convert image into a 512-dimensional CLIP embedding vector."""
    model, preprocess, _ = get_clip_model()
    
    # Load and preprocess image
    image = Image.open(image_path).convert("RGB")
    image_tensor = preprocess(image).unsqueeze(0)  # Add batch dimension
    
    # Generate embedding
    with torch.no_grad():
        image_features = model.encode_image(image_tensor)
        # Normalize the embedding
        image_features = image_features / image_features.norm(dim=-1, keepdim=True)
    
    return image_features.squeeze().numpy()


def generate_clip_text_embedding(text: str) -> np.ndarray:
    """Convert text into CLIP's 512-dimensional space (for comparing with images)."""
    model, _, tokenizer = get_clip_model()
    
    # Tokenize and encode text
    text_tokens = tokenizer([text])
    
    with torch.no_grad():
        text_features = model.encode_text(text_tokens)
        # Normalize the embedding
        text_features = text_features / text_features.norm(dim=-1, keepdim=True)
    
    return text_features.squeeze().numpy()
