"""Cosine similarity calculation for embeddings."""

import numpy as np


def cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
    """Calculate cosine similarity between two vectors.
    
    Returns a score from -1 to 1, where:
    - 1 means identical direction (very similar)
    - 0 means orthogonal (unrelated)
    - -1 means opposite direction
    """
    dot_product = np.dot(vec1, vec2)
    norm1 = np.linalg.norm(vec1)
    norm2 = np.linalg.norm(vec2)
    
    if norm1 == 0 or norm2 == 0:
        return 0.0
    
    return float(dot_product / (norm1 * norm2))
