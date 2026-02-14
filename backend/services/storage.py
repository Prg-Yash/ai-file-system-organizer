"""Storage service combining SQLite (metadata) and ChromaDB (vectors).

SQLite: Fast queries, filtering, aggregation, pagination
ChromaDB: Semantic search, RAG-ready, vector similarity
"""

from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional

import chromadb
import numpy as np

from config import SQLITE_DB_PATH, CHROMA_DB_PATH, DATA_FOLDER
from models.file_metadata import FileMetadata
from utils.logger import setup_logger


logger = setup_logger()

# Global instances
_sqlite_conn: Optional[sqlite3.Connection] = None
_chroma_client: Optional[chromadb.PersistentClient] = None
_chroma_collection = None


# =============================================================================
# INITIALIZATION
# =============================================================================

def init_storage() -> None:
    """Initialize both SQLite and ChromaDB storage."""
    # Create data folder if not exists
    DATA_FOLDER.mkdir(parents=True, exist_ok=True)
    
    _init_sqlite()
    _init_chromadb()
    logger.info("Storage initialized (SQLite + ChromaDB)")


def _init_sqlite() -> None:
    """Initialize SQLite database and create tables."""
    global _sqlite_conn
    
    _sqlite_conn = sqlite3.connect(str(SQLITE_DB_PATH), check_same_thread=False)
    _sqlite_conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    
    cursor = _sqlite_conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS files (
            id TEXT PRIMARY KEY,
            filename TEXT NOT NULL,
            original_path TEXT NOT NULL,
            new_path TEXT NOT NULL,
            category TEXT NOT NULL,
            confidence REAL NOT NULL,
            file_type TEXT NOT NULL,
            file_size INTEGER NOT NULL,
            file_hash TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            content_preview TEXT
        )
    """)
    
    # Create indexes for common queries
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_category ON files(category)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_timestamp ON files(timestamp)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_file_hash ON files(file_hash)")
    
    _sqlite_conn.commit()
    logger.info("SQLite database ready: %s", SQLITE_DB_PATH)


def _init_chromadb() -> None:
    """Initialize ChromaDB for vector storage."""
    global _chroma_client, _chroma_collection
    
    CHROMA_DB_PATH.mkdir(parents=True, exist_ok=True)
    
    _chroma_client = chromadb.PersistentClient(path=str(CHROMA_DB_PATH))
    _chroma_collection = _chroma_client.get_or_create_collection(
        name="file_embeddings",
        metadata={"description": "File content embeddings for semantic search"}
    )
    
    logger.info("ChromaDB ready: %s", CHROMA_DB_PATH)


def get_sqlite_conn() -> sqlite3.Connection:
    """Get SQLite connection, initializing if needed."""
    global _sqlite_conn
    if _sqlite_conn is None:
        init_storage()
    return _sqlite_conn


def get_chroma_collection():
    """Get ChromaDB collection, initializing if needed."""
    global _chroma_collection
    if _chroma_collection is None:
        init_storage()
    return _chroma_collection


# =============================================================================
# WRITE OPERATIONS
# =============================================================================

def store_file(metadata: FileMetadata, embedding: np.ndarray, content: str = "") -> None:
    """Store file metadata in SQLite and embedding in ChromaDB.
    
    Args:
        metadata: File metadata object
        embedding: Vector embedding (384-dim for text, 512-dim for images)
        content: Original content text for ChromaDB document storage
    """
    # Store in SQLite (metadata)
    conn = get_sqlite_conn()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT OR REPLACE INTO files 
        (id, filename, original_path, new_path, category, confidence, 
         file_type, file_size, file_hash, timestamp, content_preview)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        metadata.id,
        metadata.filename,
        metadata.original_path,
        metadata.new_path,
        metadata.category,
        metadata.confidence,
        metadata.file_type,
        metadata.file_size,
        metadata.file_hash,
        metadata.timestamp.isoformat(),
        metadata.content_preview,
    ))
    conn.commit()
    
    # Store in ChromaDB (vector)
    collection = get_chroma_collection()
    collection.upsert(
        ids=[metadata.id],
        embeddings=[embedding.tolist()],
        metadatas=[{
            "filename": metadata.filename,
            "category": metadata.category,
            "file_type": metadata.file_type,
        }],
        documents=[content[:5000] if content else metadata.filename]  # Limit content size
    )
    
    logger.info("Stored file in database: %s (ID: %s)", metadata.filename, metadata.id)


# =============================================================================
# READ OPERATIONS (SQLite - structured queries)
# =============================================================================

def get_all_files(limit: int = 100, offset: int = 0) -> list[dict]:
    """Get all files with pagination."""
    conn = get_sqlite_conn()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM files 
        ORDER BY timestamp DESC 
        LIMIT ? OFFSET ?
    """, (limit, offset))
    
    return [dict(row) for row in cursor.fetchall()]


def get_files_by_category(category: str, limit: int = 100) -> list[dict]:
    """Get files filtered by category."""
    conn = get_sqlite_conn()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM files 
        WHERE category = ? 
        ORDER BY timestamp DESC 
        LIMIT ?
    """, (category, limit))
    
    return [dict(row) for row in cursor.fetchall()]


def get_recent_files(days: int = 7, limit: int = 50) -> list[dict]:
    """Get files from the last N days."""
    conn = get_sqlite_conn()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM files 
        WHERE timestamp > datetime('now', ?)
        ORDER BY timestamp DESC 
        LIMIT ?
    """, (f"-{days} days", limit))
    
    return [dict(row) for row in cursor.fetchall()]


def get_category_stats() -> dict[str, int]:
    """Get count of files per category."""
    conn = get_sqlite_conn()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT category, COUNT(*) as count 
        FROM files 
        GROUP BY category 
        ORDER BY count DESC
    """)
    
    return {row["category"]: row["count"] for row in cursor.fetchall()}


def get_total_files() -> int:
    """Get total number of files in database."""
    conn = get_sqlite_conn()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) as count FROM files")
    return cursor.fetchone()["count"]


def get_file_by_hash(file_hash: str) -> Optional[dict]:
    """Check if file with this hash already exists (duplicate detection)."""
    conn = get_sqlite_conn()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM files WHERE file_hash = ?", (file_hash,))
    row = cursor.fetchone()
    return dict(row) if row else None


def get_file_by_id(file_id: str) -> Optional[dict]:
    """Get file by ID."""
    conn = get_sqlite_conn()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM files WHERE id = ?", (file_id,))
    row = cursor.fetchone()
    return dict(row) if row else None


# =============================================================================
# SEARCH OPERATIONS (ChromaDB - semantic search)
# =============================================================================

def search_similar_files(query_embedding: np.ndarray, n_results: int = 5) -> list[dict]:
    """Find files with similar embeddings (semantic search).
    
    Args:
        query_embedding: Vector to search with
        n_results: Number of results to return
        
    Returns:
        List of matching files with similarity scores
    """
    collection = get_chroma_collection()
    
    results = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=n_results,
        include=["metadatas", "distances", "documents"]
    )
    
    # Combine with SQLite metadata for full info
    files = []
    if results["ids"] and results["ids"][0]:
        for i, file_id in enumerate(results["ids"][0]):
            file_data = get_file_by_id(file_id)
            if file_data:
                # Distance is L2, convert to similarity (lower distance = more similar)
                distance = results["distances"][0][i] if results["distances"] else 0
                similarity = 1 / (1 + distance)  # Convert to 0-1 similarity
                file_data["similarity"] = similarity
                files.append(file_data)
    
    return files


def search_by_text(query_text: str, n_results: int = 5) -> list[dict]:
    """Search files using text query (uses ChromaDB's built-in embedding).
    
    Note: For better results, generate embedding externally and use search_similar_files.
    """
    collection = get_chroma_collection()
    
    results = collection.query(
        query_texts=[query_text],
        n_results=n_results,
        include=["metadatas", "distances"]
    )
    
    files = []
    if results["ids"] and results["ids"][0]:
        for i, file_id in enumerate(results["ids"][0]):
            file_data = get_file_by_id(file_id)
            if file_data:
                distance = results["distances"][0][i] if results["distances"] else 0
                file_data["similarity"] = 1 / (1 + distance)
                files.append(file_data)
    
    return files


# =============================================================================
# DELETE OPERATIONS
# =============================================================================

def delete_file(file_id: str) -> bool:
    """Delete file from both SQLite and ChromaDB."""
    # Delete from SQLite
    conn = get_sqlite_conn()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM files WHERE id = ?", (file_id,))
    deleted = cursor.rowcount > 0
    conn.commit()
    
    # Delete from ChromaDB
    if deleted:
        collection = get_chroma_collection()
        try:
            collection.delete(ids=[file_id])
        except Exception:
            pass  # May not exist in ChromaDB
    
    return deleted


# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def close_storage() -> None:
    """Close database connections."""
    global _sqlite_conn
    if _sqlite_conn:
        _sqlite_conn.close()
        _sqlite_conn = None
    logger.info("Storage connections closed")
