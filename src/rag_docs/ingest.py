import argparse
import sys
from pathlib import Path

from pypdf import PdfReader

from .chunking import chunk_text
from .config import Settings
from .embeddings import embed
from .store import VectorStore

SUPPORTED = {".pdf", ".txt", ".md"}


def read_document(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        return "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
    return path.read_text(encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the search index from documents.")
    parser.add_argument("source", type=Path, nargs="?", default=Path("data/raw"), help="folder with documents")
    args = parser.parse_args(argv)

    settings = Settings.from_env()
    files = sorted(f for f in args.source.rglob("*") if f.is_file() and f.suffix.lower() in SUPPORTED)
    if not files:
        print(f"No {', '.join(sorted(SUPPORTED))} files under {args.source}", file=sys.stderr)
        return 1

    chunks = [c for f in files for c in chunk_text(f.relative_to(args.source).as_posix(), read_document(f))]
    if not chunks:
        print("The documents contained no text (scanned PDFs need OCR).", file=sys.stderr)
        return 1

    vectors = embed([c.text for c in chunks], settings)
    store = VectorStore(len(vectors[0]))
    store.add(chunks, vectors)
    store.save(settings.index_dir)
    print(f"Indexed {len(chunks)} chunks from {len(files)} files into {settings.index_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
