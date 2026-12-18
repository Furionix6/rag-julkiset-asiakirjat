import json
from dataclasses import asdict
from pathlib import Path

import numpy as np

from .chunking import Chunk


class VectorStore:
    """In-memory cosine-similarity index, saved as vectors.npy + chunks.json.

    Deliberately simple for milestone 1; replaced by a vector database in milestone 4.
    """

    def __init__(self, dim: int):
        self.dim = dim
        self.vectors = np.empty((0, dim), dtype=np.float32)
        self.chunks: list[Chunk] = []

    def add(self, chunks: list[Chunk], vectors) -> None:
        array = np.asarray(vectors, dtype=np.float32)
        if array.ndim != 2 or array.shape[1] != self.dim or array.shape[0] != len(chunks):
            raise ValueError(f"expected {len(chunks)} vectors of dimension {self.dim}, got shape {array.shape}")
        # Normalised once here, so search is a plain dot product.
        array = array / np.clip(np.linalg.norm(array, axis=1, keepdims=True), 1e-12, None)
        self.vectors = np.vstack([self.vectors, array])
        self.chunks.extend(chunks)

    def search(self, query_vector, k: int = 5) -> list[tuple[Chunk, float]]:
        if not self.chunks:
            return []
        query = np.asarray(query_vector, dtype=np.float32)
        query = query / max(float(np.linalg.norm(query)), 1e-12)
        scores = self.vectors @ query
        top = np.argsort(-scores)[:k]
        return [(self.chunks[i], float(scores[i])) for i in top]

    def save(self, path: Path) -> None:
        path.mkdir(parents=True, exist_ok=True)
        np.save(path / "vectors.npy", self.vectors)
        (path / "chunks.json").write_text(
            json.dumps([asdict(c) for c in self.chunks], ensure_ascii=False), encoding="utf-8"
        )

    @classmethod
    def load(cls, path: Path) -> "VectorStore":
        vectors = np.load(path / "vectors.npy")
        store = cls(vectors.shape[1])
        store.vectors = vectors
        store.chunks = [Chunk(**c) for c in json.loads((path / "chunks.json").read_text(encoding="utf-8"))]
        return store
