import pytest

from rag_docs.answer import build_messages
from rag_docs.chunking import Chunk
from rag_docs.store import VectorStore

CHUNKS = [Chunk("a.txt", 0, "kissat"), Chunk("b.txt", 0, "koirat"), Chunk("c.txt", 0, "linnut")]
VECTORS = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.7, 0.7, 0.0]]


def make_store() -> VectorStore:
    store = VectorStore(3)
    store.add(CHUNKS, VECTORS)
    return store


def test_search_ranks_by_cosine_similarity():
    hits = make_store().search([0.9, 0.1, 0.0], k=2)
    assert [c.doc_id for c, _ in hits] == ["a.txt", "c.txt"]
    assert hits[0][1] > hits[1][1]


def test_empty_store_returns_nothing():
    assert VectorStore(3).search([1.0, 0.0, 0.0]) == []


def test_dimension_mismatch_is_rejected():
    with pytest.raises(ValueError):
        VectorStore(3).add(CHUNKS[:1], [[1.0, 0.0]])


def test_save_and_load_round_trip(tmp_path):
    make_store().save(tmp_path)
    loaded = VectorStore.load(tmp_path)
    assert loaded.chunks == CHUNKS
    assert [c.doc_id for c, _ in loaded.search([0.0, 1.0, 0.0], k=1)] == ["b.txt"]


def test_prompt_numbers_the_passages():
    hits = make_store().search([1.0, 0.0, 0.0], k=2)
    user = build_messages("Mitä?", hits)[1]["content"]
    assert "[1] (a.txt) kissat" in user
    assert "[2]" in user
    assert user.endswith("Kysymys: Mitä?")
