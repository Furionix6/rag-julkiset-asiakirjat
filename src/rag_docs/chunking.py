from dataclasses import dataclass


@dataclass(frozen=True)
class Chunk:
    doc_id: str
    index: int
    text: str


def chunk_text(doc_id: str, text: str, size: int = 1200, overlap: int = 200) -> list[Chunk]:
    """Split text into overlapping chunks of about `size` characters, cutting at a space where possible.

    Overlap keeps a sentence that straddles a boundary findable from both chunks.
    """
    if size <= 0:
        raise ValueError("size must be positive")
    if not 0 <= overlap < size:
        raise ValueError("overlap must be between 0 and size - 1")

    text = " ".join(text.split())
    chunks: list[Chunk] = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            cut = text.rfind(" ", start + size // 2, end)
            if cut != -1:
                end = cut
        piece = text[start:end].strip()
        if piece:
            chunks.append(Chunk(doc_id, len(chunks), piece))
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks
