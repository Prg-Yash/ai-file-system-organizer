"""
CLI tool for querying the file database.
Run: python cli.py
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from services.storage import (
    init_storage,
    get_all_files,
    get_files_by_category,
    get_category_stats,
    get_total_files,
    get_recent_files,
    search_by_text,
    search_similar_files,
    get_file_by_hash
)


def print_header(title: str) -> None:
    """Print a formatted header."""
    print("\n" + "=" * 50)
    print(f"  {title}")
    print("=" * 50)


def print_file(file: dict, index: int = None) -> None:
    """Print a single file's info."""
    prefix = f"[{index}] " if index is not None else ""
    print(f"\n{prefix}{file['filename']}")
    print(f"    Category: {file['category']} ({file['confidence']:.1%} confidence)")
    print(f"    Type: {file['file_type']} | Size: {file['file_size']:,} bytes")
    print(f"    Path: {file['file_path']}")
    print(f"    Added: {file['created_at']}")


def cmd_list_all() -> None:
    """List all stored files."""
    files = get_all_files()
    print_header(f"All Files ({len(files)} total)")
    
    if not files:
        print("\nNo files stored yet. Drop some files in your monitored folder!")
        return
    
    for i, file in enumerate(files, 1):
        print_file(file, i)


def cmd_stats() -> None:
    """Show category statistics."""
    stats = get_category_stats()
    total = get_total_files()
    
    print_header(f"Category Statistics ({total} files)")
    
    if not stats:
        print("\nNo files stored yet.")
        return
    
    print(f"\n{'Category':<20} {'Count':>8} {'Percentage':>12}")
    print("-" * 42)
    
    for category, count in sorted(stats.items(), key=lambda x: x[1], reverse=True):
        pct = (count / total * 100) if total > 0 else 0
        print(f"{category:<20} {count:>8} {pct:>11.1f}%")


def cmd_recent(n: int = 10) -> None:
    """Show recently added files."""
    files = get_recent_files(n)
    print_header(f"Recent Files (last {n})")
    
    if not files:
        print("\nNo files stored yet.")
        return
    
    for i, file in enumerate(files, 1):
        print_file(file, i)


def cmd_category(category: str) -> None:
    """List files in a specific category."""
    files = get_files_by_category(category)
    print_header(f"Files in '{category}' ({len(files)} files)")
    
    if not files:
        print(f"\nNo files found in category '{category}'.")
        return
    
    for i, file in enumerate(files, 1):
        print_file(file, i)


def cmd_search(query: str, n: int = 5) -> None:
    """Semantic search for files."""
    print_header(f"Search: '{query}'")
    print("\nSearching (generating embedding)...")
    
    results = search_by_text(query, n)
    
    if not results:
        print("\nNo matching files found.")
        return
    
    print(f"\nFound {len(results)} results:")
    
    for i, (file, score) in enumerate(results, 1):
        print(f"\n[{i}] {file['filename']} (similarity: {score:.1%})")
        print(f"    Category: {file['category']}")
        print(f"    Path: {file['file_path']}")


def cmd_similar(file_hash: str, n: int = 5) -> None:
    """Find files similar to a given file."""
    # First, find the file
    file = get_file_by_hash(file_hash)
    
    if not file:
        print(f"\nFile with hash '{file_hash}' not found.")
        return
    
    print_header(f"Files Similar to: {file['filename']}")
    
    results = search_similar_files(file_hash, n)
    
    if not results:
        print("\nNo similar files found.")
        return
    
    print(f"\nFound {len(results)} similar files:")
    
    for i, (similar_file, score) in enumerate(results, 1):
        print(f"\n[{i}] {similar_file['filename']} (similarity: {score:.1%})")
        print(f"    Category: {similar_file['category']}")


def cmd_help() -> None:
    """Show help message."""
    print_header("AI File Organizer CLI")
    print("""
Commands:
  list              List all stored files
  stats             Show category statistics
  recent [n]        Show n most recent files (default: 10)
  category <name>   List files in a category
  search <query>    Semantic search for files
  help              Show this help message
  exit              Exit the CLI

Examples:
  > list
  > stats
  > recent 5
  > category Finance
  > search budget planning documents
  > search photos from vacation
""")


def main() -> None:
    """Main CLI loop."""
    print("\n🗂️  AI File Organizer CLI")
    print("Type 'help' for available commands\n")
    
    # Initialize storage
    init_storage()
    print("Storage connected.\n")
    
    while True:
        try:
            user_input = input("> ").strip()
            
            if not user_input:
                continue
            
            parts = user_input.split(maxsplit=1)
            cmd = parts[0].lower()
            args = parts[1] if len(parts) > 1 else ""
            
            if cmd == "exit" or cmd == "quit":
                print("Goodbye!")
                break
            elif cmd == "help":
                cmd_help()
            elif cmd == "list":
                cmd_list_all()
            elif cmd == "stats":
                cmd_stats()
            elif cmd == "recent":
                n = int(args) if args else 10
                cmd_recent(n)
            elif cmd == "category":
                if not args:
                    print("Usage: category <name>")
                else:
                    cmd_category(args)
            elif cmd == "search":
                if not args:
                    print("Usage: search <query>")
                else:
                    cmd_search(args)
            else:
                print(f"Unknown command: {cmd}. Type 'help' for available commands.")
                
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()
