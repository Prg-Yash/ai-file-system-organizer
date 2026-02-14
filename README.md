# AI Self-Organizing File System

A fully offline desktop application that monitors folders and uses local AI models to automatically categorize and organize files based on semantic understanding.

## Overview

This system watches a designated folder (like Downloads), analyzes new files using embeddings, determines their semantic category, and moves them into intelligently organized folders—all without internet connectivity or external APIs.

## Why This is "AI"

Unlike rule-based organization (by extension or keywords), this system:

- **Understands semantic meaning** through embeddings (vector representations of content)
- **Learns patterns** from file content, not just metadata
- **Makes probabilistic decisions** using similarity scoring
- **Adapts** through metadata tracking and optional user feedback

## Features

- ✅ Real-time file monitoring with watchdog
- ✅ Multi-format support (PDF, images, text, documents)
- ✅ Local embeddings using sentence-transformers & CLIP
- ✅ Semantic similarity-based categorization
- ✅ Confidence scoring for predictions
- ✅ Automatic folder structure creation
- ✅ SQLite metadata storage
- ✅ Loop prevention and duplicate handling
- ✅ Optional web dashboard for monitoring

## Tech Stack

| Component        | Technology                                 |
| ---------------- | ------------------------------------------ |
| Backend          | Python 3.9+                                |
| File Monitoring  | `watchdog`                                 |
| Text Embeddings  | `sentence-transformers` (all-MiniLM-L6-v2) |
| Image Embeddings | `open_clip` or lightweight CLIP model      |
| Text Extraction  | `PyMuPDF`, `python-docx`                   |
| Image Processing | `Pillow`                                   |
| ML/Similarity    | `scikit-learn`, cosine similarity          |
| Storage          | SQLite                                     |
| API (Optional)   | FastAPI                                    |
| UI (Optional)    | Next.js                                    |

## Core AI Concepts

### Embeddings

**What**: Dense vector representations of content (e.g., [0.23, -0.45, 0.67, ...])  
**Why**: Capture semantic meaning—similar content produces similar vectors  
**Example**: "invoice.pdf" and "receipt.pdf" have closer vectors than "cat.jpg"

### Cosine Similarity

**Formula**: $\text{similarity} = \frac{A \cdot B}{||A|| \times ||B||}$  
**Range**: -1 to 1 (1 = identical, 0 = orthogonal, -1 = opposite)  
**Usage**: Compare file embedding to category embeddings to find best match

### Categorization Approaches

| Method            | Description                            | When to Use                   |
| ----------------- | -------------------------------------- | ----------------------------- |
| **Rule-based**    | IF extension==".pdf" THEN "Documents"  | Simple MVP, fast              |
| **Similarity**    | Compare to predefined category vectors | This project (MVP)            |
| **Clustering**    | Unsupervised grouping (KMeans, DBSCAN) | Unknown categories            |
| **Fine-tuned ML** | Trained classifier on labeled data     | Production with training data |

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                       FILE SYSTEM                            │
│                    (Monitored Folder)                        │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    WATCHER MODULE                            │
│               (watchdog file system events)                  │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   PROCESSOR MODULE                           │
│  • Detect file type                                          │
│  • Extract content (text/image features)                     │
│  • Generate embedding vector                                 │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                  CLASSIFIER MODULE                           │
│  • Load category embeddings                                  │
│  • Calculate cosine similarity                               │
│  • Find best match + confidence score                        │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                  ORGANIZER MODULE                            │
│  • Create category folder if needed                          │
│  • Move file to destination                                  │
│  • Check for duplicates/loops                                │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   STORAGE MODULE                             │
│  • Log metadata (timestamp, category, confidence)            │
│  • Store embeddings for caching                              │
│  • Track user corrections                                    │
└─────────────────────────────────────────────────────────────┘
```

## Data Flow Example

**User downloads**: `invoice_jan_2026.pdf`, `golden_retriever.jpg`, `meeting_notes.txt`

### Flow for invoice_jan_2026.pdf

1. **Detection**: Watchdog fires `on_created` event
2. **Processing**:
   - Detect type → PDF
   - Extract text → "Invoice #12345, Total: $250.00..."
   - Generate embedding → `[0.12, -0.34, 0.56, ...]` (384-dim vector)
3. **Classification**:
   - Compare to category embeddings:
     - `Finance`: similarity = 0.89
     - `Images`: similarity = 0.12
     - `Documents`: similarity = 0.67
   - **Decision**: Finance (confidence: 89%)
4. **Organization**:
   - Create `~/Organized/Finance/` if not exists
   - Move file → `~/Organized/Finance/invoice_jan_2026.pdf`
5. **Storage**: Log to SQLite:
   ```sql
   INSERT INTO file_metadata (name, category, confidence, timestamp)
   VALUES ('invoice_jan_2026.pdf', 'Finance', 0.89, '2026-02-13 10:30:00');
   ```

### Flow for golden_retriever.jpg

1. Extract image features using CLIP
2. Generate image embedding
3. Compare to categories → Best match: `Animals` (0.91)
4. Move to `~/Organized/Animals/`

### Flow for meeting_notes.txt

1. Read text content
2. Generate text embedding
3. Compare to categories → Best match: `Work` (0.78)
4. Move to `~/Organized/Work/`

## Project Structure

```
ai-file-system-organizing/
├── backend/
│   ├── main.py                    # Entry point
│   ├── config.py                  # Configuration (paths, thresholds)
│   ├── models/                    # Data models
│   │   └── file_metadata.py       # File metadata schema
│   ├── services/
│   │   ├── watcher.py             # File system monitoring
│   │   ├── processor.py           # Content extraction
│   │   ├── embedding_engine.py    # Embedding generation
│   │   ├── classifier.py          # Categorization logic
│   │   ├── organizer.py           # File moving logic
│   │   └── storage.py             # SQLite operations
│   ├── utils/
│   │   ├── extractors.py          # PDF, DOCX, image extractors
│   │   ├── similarity.py          # Cosine similarity functions
│   │   └── logger.py              # Logging setup
│   ├── categories/
│   │   └── predefined.py          # Default category definitions
│   ├── api/                       # Optional REST API
│   │   └── routes.py              # FastAPI endpoints
│   ├── requirements.txt
│   └── tests/
│       ├── test_watcher.py
│       ├── test_processor.py
│       └── test_classifier.py
├── frontend/                      # Optional Next.js dashboard
│   ├── pages/
│   │   ├── index.tsx              # Dashboard
│   │   └── settings.tsx           # Configuration UI
│   ├── components/
│   │   ├── FileList.tsx           # Recent files
│   │   └── Stats.tsx              # Statistics
│   └── package.json
├── data/
│   ├── organized.db               # SQLite database
│   └── models/                    # Pre-downloaded model files
├── logs/
│   └── organizer.log
└── README.md
```

## Installation

### Prerequisites

```bash
# Python 3.9+, pip, Node.js (optional for UI)
```

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Download models (happens automatically on first run)
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
```

### Frontend Setup (Optional)

```bash
cd frontend
npm install
npm run dev  # Starts on http://localhost:3000
```

## Configuration

Edit `backend/config.py`:

```python
MONITORED_FOLDER = "C:/Users/YourName/Downloads"
OUTPUT_FOLDER = "C:/Users/YourName/Organized"
CONFIDENCE_THRESHOLD = 0.6  # Minimum confidence to organize
CHECK_INTERVAL = 2  # Seconds between checks
MAX_FILE_SIZE_MB = 100  # Skip files larger than this

CATEGORIES = {
    "Finance": ["invoice", "receipt", "tax", "bank statement"],
    "Work": ["meeting notes", "presentation", "report"],
    "Images": ["photo", "picture", "screenshot"],
    "Personal": ["resume", "passport", "certificate"],
}
```

## Usage

### Start the Organizer

```bash
cd backend
python main.py
```

Output:

```
[2026-02-13 10:00:00] INFO: Loading embedding models...
[2026-02-13 10:00:05] INFO: Models loaded successfully
[2026-02-13 10:00:05] INFO: Watching: C:/Users/Yash/Downloads
[2026-02-13 10:00:05] INFO: Output: C:/Users/Yash/Organized
[2026-02-13 10:30:15] INFO: New file detected: invoice.pdf
[2026-02-13 10:30:16] INFO: Categorized as 'Finance' (confidence: 0.89)
[2026-02-13 10:30:16] INFO: Moved to: C:/Users/Yash/Organized/Finance/invoice.pdf
```

### Access Dashboard (Optional)

```bash
cd frontend
npm run dev
```

Navigate to `http://localhost:3000` to see:

- Recently organized files
- Category distribution
- Confidence score trends
- Manual recategorization options

## Implementation Roadmap

### Day 1: Core Monitoring & Extraction (6-8 hours)

**Hours 1-2**: Project Setup

- Create folder structure
- Set up virtual environment
- Install dependencies
- Initialize SQLite database schema

**Hours 3-4**: File Watcher

```python
# Implement watcher.py
- FileSystemEventHandler with on_created()
- Filter relevant file types
- Queue system for processing
- Debouncing for duplicate events
```

**Hours 5-8**: Content Extraction

```python
# Implement processor.py and utils/extractors.py
- PDF text extraction (PyMuPDF)
- DOCX extraction (python-docx)
- Image loading (Pillow)
- Text file reading
- File type detection
```

**Deliverable**: System detects new files and extracts content

---

### Day 2: AI Embeddings & Categorization (8-10 hours)

**Hours 1-3**: Embedding Engine

```python
# Implement embedding_engine.py
- Load sentence-transformers model
- Load CLIP model (optional)
- Text → embedding function
- Image → embedding function
- Caching layer for performance
```

**Hours 4-5**: Category System

```python
# Implement categories/predefined.py
- Define default categories with keywords
- Generate category embeddings
- Store as JSON or in DB
```

**Hours 6-8**: Classifier Logic

```python
# Implement classifier.py and utils/similarity.py
- Cosine similarity calculation
- Compare file embedding to all categories
- Return top match + confidence score
- Handle low-confidence cases (threshold)
```

**Hours 9-10**: Testing

- Unit tests for embeddings
- Test similarity calculations
- Verify categorization logic

**Deliverable**: System correctly categorizes sample files

---

### Day 3: Organization Logic & Polish (6-8 hours)

**Hours 1-3**: File Organization

```python
# Implement organizer.py
- Create category folders dynamically
- Move files with error handling
- Duplicate detection (hash checking)
- Loop prevention (track processed files)
- Permission error handling
```

**Hours 4-5**: Metadata & Logging

```python
# Implement storage.py
- SQLite CRUD operations
- Store file metadata (path, category, confidence, timestamp)
- Log user corrections (optional)
- Query functions for dashboard
```

**Hours 6-7**: Integration & Testing

- Connect all modules in main.py
- End-to-end testing with real files
- Edge case testing (large files, unsupported formats)

**Hour 8**: Documentation & Cleanup

- Finalize README
- Add code comments
- Create example config file

**Deliverable**: Fully functional MVP

---

## Functional Requirements Implementation

### 1. Folder Selection

```python
# config.py - Hardcoded or environment variable
MONITORED_FOLDER = os.getenv("WATCH_FOLDER", "./Downloads")
OUTPUT_FOLDER = os.getenv("OUTPUT_FOLDER", "./Organized")
```

### 2. Real-time Monitoring

```python
# watcher.py
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class FileHandler(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory:
            process_file(event.src_path)
```

### 3. File Type Detection

```python
# processor.py
import mimetypes

def detect_file_type(filepath):
    mime_type, _ = mimetypes.guess_type(filepath)
    if mime_type:
        if mime_type.startswith('text'):
            return 'text'
        elif mime_type.startswith('image'):
            return 'image'
        elif 'pdf' in mime_type:
            return 'pdf'
    return 'unknown'
```

### 4. Content Extraction

```python
# utils/extractors.py
import fitz  # PyMuPDF
from docx import Document
from PIL import Image

def extract_pdf_text(filepath):
    doc = fitz.open(filepath)
    return " ".join([page.get_text() for page in doc])

def extract_docx_text(filepath):
    doc = Document(filepath)
    return " ".join([para.text for para in doc.paragraphs])

def extract_image_features(filepath):
    return Image.open(filepath)  # Passed to CLIP
```

### 5. Embedding Generation

```python
# embedding_engine.py
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('all-MiniLM-L6-v2')

def get_text_embedding(text):
    return model.encode(text, convert_to_numpy=True)
```

### 6. Category Representation

```python
# categories/predefined.py
CATEGORIES = {
    "Finance": "invoices receipts bank statements taxes financial documents",
    "Work": "project reports meetings presentations business",
    "Images": "photos pictures screenshots graphics",
    "Personal": "resume passport certificates personal documents"
}

# Generate embeddings once
category_embeddings = {
    name: model.encode(description)
    for name, description in CATEGORIES.items()
}
```

### 7. Similarity Calculation

```python
# utils/similarity.py
import numpy as np

def cosine_similarity(vec1, vec2):
    return np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))
```

### 8. Categorization Decision

```python
# classifier.py
def classify_file(file_embedding, category_embeddings, threshold=0.6):
    scores = {
        cat: cosine_similarity(file_embedding, cat_emb)
        for cat, cat_emb in category_embeddings.items()
    }
    best_category = max(scores, key=scores.get)
    confidence = scores[best_category]

    if confidence < threshold:
        return "Uncategorized", confidence
    return best_category, confidence
```

### 9. Confidence Scoring

Confidence = cosine similarity score (0-1)

- **> 0.8**: Very high confidence, auto-organize
- **0.6-0.8**: Medium confidence, organize but flag for review
- **< 0.6**: Low confidence, move to "Uncategorized" folder

### 10. File Moving Logic

```python
# organizer.py
import shutil
from pathlib import Path

def move_file(src_path, category, output_folder):
    dest_folder = Path(output_folder) / category
    dest_folder.mkdir(parents=True, exist_ok=True)

    dest_path = dest_folder / Path(src_path).name

    # Handle duplicates
    counter = 1
    while dest_path.exists():
        stem = Path(src_path).stem
        suffix = Path(src_path).suffix
        dest_path = dest_folder / f"{stem}_{counter}{suffix}"
        counter += 1

    shutil.move(src_path, dest_path)
    return str(dest_path)
```

### 11. Loop Prevention

```python
# watcher.py
processed_files = set()

def process_file(filepath):
    file_hash = hash_file(filepath)
    if file_hash in processed_files:
        return  # Already processed

    processed_files.add(file_hash)
    # ... continue processing

# Also ignore the output folder from monitoring
observer.schedule(handler, MONITORED_FOLDER, recursive=False)
```

### 12. Metadata Storage

```python
# storage.py (SQLite schema)
CREATE TABLE file_metadata (
    id INTEGER PRIMARY KEY,
    filename TEXT NOT NULL,
    original_path TEXT,
    category TEXT,
    confidence REAL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    file_hash TEXT,
    embedding BLOB
);
```

### 13. Logging System

```python
# utils/logger.py
import logging

logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s: %(message)s',
    handlers=[
        logging.FileHandler('logs/organizer.log'),
        logging.StreamHandler()
    ]
)
```

### 14. User Correction Flow (Optional)

```python
# User moves file manually from Finance to Work
# System learns: this pattern → Work category

def record_user_correction(file_id, old_category, new_category):
    # Log correction to DB
    cursor.execute("""
        INSERT INTO user_corrections (file_id, old_cat, new_cat)
        VALUES (?, ?, ?)
    """, (file_id, old_category, new_category))

    # Future: Use corrections to fine-tune category embeddings
```

## Edge Case Handling

### Large Files

```python
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB

if os.path.getsize(filepath) > MAX_FILE_SIZE:
    logger.warning(f"File too large: {filepath}")
    # Option: Use filename only for embedding
    # Or: Skip and move to "Large Files" folder
```

### Unsupported Formats

```python
SUPPORTED_TYPES = ['.pdf', '.txt', '.docx', '.jpg', '.png']

if Path(filepath).suffix.lower() not in SUPPORTED_TYPES:
    # Move to "Other" category based on extension only
    return classify_by_extension(filepath)
```

### Low Confidence

```python
if confidence < CONFIDENCE_THRESHOLD:
    category = "Uncategorized"
    logger.info(f"Low confidence ({confidence:.2f}), moving to {category}")
```

### Duplicate Files

```python
import hashlib

def hash_file(filepath):
    hasher = hashlib.md5()
    with open(filepath, 'rb') as f:
        hasher.update(f.read())
    return hasher.hexdigest()

# Check if hash exists in DB before processing
```

### Permission Errors

```python
try:
    shutil.move(src, dest)
except PermissionError:
    logger.error(f"Permission denied: {src}")
    # Retry after delay or skip
except Exception as e:
    logger.error(f"Failed to move {src}: {e}")
```

## Performance Considerations

### Background Processing

```python
# Use threading for non-blocking operations
import threading
from queue import Queue

file_queue = Queue()

def worker():
    while True:
        filepath = file_queue.get()
        process_file(filepath)
        file_queue.task_done()

# Start worker threads
for _ in range(4):
    threading.Thread(target=worker, daemon=True).start()
```

### Caching Embeddings

```python
# Cache category embeddings (load once)
category_embeddings = load_category_embeddings()  # Global

# Cache file embeddings in DB for duplicate detection
def get_or_create_embedding(filepath):
    file_hash = hash_file(filepath)
    cached = db.get_embedding(file_hash)
    if cached:
        return cached

    embedding = generate_embedding(filepath)
    db.store_embedding(file_hash, embedding)
    return embedding
```

### Batch Processing

```python
# Process multiple files at once if backlog exists
def process_batch(filepaths):
    texts = [extract_text(fp) for fp in filepaths]
    embeddings = model.encode(texts)  # Batch encoding is faster
    for fp, emb in zip(filepaths, embeddings):
        classify_and_move(fp, emb)
```

### Async Operations

```python
import asyncio

async def process_file_async(filepath):
    # I/O bound operations can be async
    content = await extract_content_async(filepath)
    embedding = await generate_embedding_async(content)
    await classify_and_move_async(filepath, embedding)
```

## Testing Strategy

### Unit Tests

```python
# tests/test_similarity.py
def test_cosine_similarity():
    vec1 = np.array([1, 0, 0])
    vec2 = np.array([1, 0, 0])
    assert cosine_similarity(vec1, vec2) == 1.0

# tests/test_classifier.py
def test_classification():
    file_emb = model.encode("invoice for January")
    cat, conf = classify_file(file_emb, category_embeddings)
    assert cat == "Finance"
    assert conf > 0.7
```

### Integration Tests

```python
# tests/test_e2e.py
def test_full_pipeline():
    # Create test file
    test_file = "test_invoice.pdf"
    create_test_pdf(test_file, "Invoice #123")

    # Process
    process_file(test_file)

    # Verify
    assert Path("Organized/Finance/test_invoice.pdf").exists()
```

## Future Improvements

### 1. Reinforcement Learning from User Actions

- Track when users manually move files
- Update category embeddings based on corrections
- Weight recent corrections higher

### 2. Semantic Search

```python
def search_files(query):
    query_emb = model.encode(query)
    results = []
    for file in db.get_all_files():
        similarity = cosine_similarity(query_emb, file.embedding)
        results.append((file, similarity))
    return sorted(results, key=lambda x: x[1], reverse=True)
```

### 3. Smart Renaming

```python
# Use LLM or templates to rename files
"Screenshot 2026-02-13.png" → "Meeting_Notes_Screenshot.png"
```

### 4. Duplicate Detection

```python
# Find similar files across system using embeddings
def find_duplicates(threshold=0.95):
    files = db.get_all_embeddings()
    for i, file1 in enumerate(files):
        for file2 in files[i+1:]:
            if cosine_similarity(file1.emb, file2.emb) > threshold:
                yield (file1, file2)
```

### 5. LLM Explanation Layer

```python
# Add local LLM (e.g., Ollama + Llama) to explain decisions
explanation = llm.generate(f"""
Why was '{filename}' categorized as '{category}'?
Content summary: {content[:200]}
""")
```

### 6. Multi-modal Learning

- Combine text OCR from images with image features
- Use CLIP for image-text cross-modal understanding

### 7. Time-based Categories

- Automatically create year/month subfolders
- Archive old files to "Archive/2025/Finance"

### 8. Cloud Sync Integration

- Optional backup to cloud storage
- Sync organized structure across devices

### 9. Advanced Clustering

```python
# Use HDBSCAN or DBSCAN to discover new categories
from sklearn.cluster import HDBSCAN

clusterer = HDBSCAN(min_cluster_size=5)
labels = clusterer.fit_predict(all_embeddings)
# Suggest new categories based on clusters
```

### 10. Performance Dashboard

- Real-time accuracy metrics
- Category distribution charts
- Processing time analytics

## License

MIT License - Free to use and modify

## Contributing

Contributions welcome! Areas for improvement:

- Additional file format support
- Better category templates
- UI enhancements
- Performance optimization

## Support

For issues or questions, open a GitHub issue or contribute to discussions.

---

**Built with ❤️ using Python, sentence-transformers, and local AI**
