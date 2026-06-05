"""Ingest .md / .txt files from a folder into the vector store.

Usage:
    python -m scripts.ingest data/seed
    python -m scripts.ingest data/seed --reset      # drop collection first
    python -m scripts.ingest data/seed --chunk 1000 --overlap 150
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Allow running as `python -m scripts.ingest` or `python scripts/ingest.py`.
if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db.vector_store import vector_store


def chunk_text(text: str, size: int = 800, overlap: int = 100) -> list[str]:
    """Naive fixed-window chunker. Overlap preserves context across boundaries."""
    text = text.strip()
    if not text:
        return []
    if size <= overlap:
        raise ValueError("chunk size must be greater than overlap")
    chunks: list[str] = []
    step = size - overlap
    for start in range(0, len(text), step):
        piece = text[start : start + size].strip()
        if piece:
            chunks.append(piece)
        if start + size >= len(text):
            break
    return chunks


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="Folder containing .md / .txt files")
    parser.add_argument("--chunk", type=int, default=800, help="Chunk size (chars)")
    parser.add_argument("--overlap", type=int, default=100, help="Chunk overlap (chars)")
    parser.add_argument("--reset", action="store_true", help="Drop the existing collection before ingesting")
    args = parser.parse_args()

    if not args.path.exists():
        print(f"❌ path not found: {args.path}", file=sys.stderr)
        return 1

    if args.reset:
        print("⚠️  resetting collection…")
        try:
            vector_store.reset()
        except Exception as e:
            print(f"   (reset skipped: {e})")

    files = sorted(list(args.path.glob("**/*.md")) + list(args.path.glob("**/*.txt")))
    if not files:
        print(f"❌ no .md or .txt files found under {args.path}", file=sys.stderr)
        return 1

    total_chunks = 0
    for fpath in files:
        text = fpath.read_text(encoding="utf-8")
        pieces = chunk_text(text, size=args.chunk, overlap=args.overlap)
        if not pieces:
            print(f"  · {fpath.name}: empty, skipped")
            continue
        rel = fpath.relative_to(args.path)
        metadatas = [
            {"source": str(rel), "chunk_index": i, "filename": fpath.name}
            for i in range(len(pieces))
        ]
        vector_store.add(pieces, metadatas=metadatas)
        total_chunks += len(pieces)
        print(f"  · {fpath.name}: {len(pieces)} chunks")

    final_count = vector_store.count()
    print(f"\n✅ done. ingested {len(files)} files / {total_chunks} new chunks. "
          f"collection now has {final_count} total chunks.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
