import pytest

from rag_docs.chunking import chunk_text


def test_short_text_is_one_chunk():
    chunks = chunk_text("a.txt", "Lyhyt   teksti\n\nkahdella rivillä.")
    assert [c.text for c in chunks] == ["Lyhyt teksti kahdella rivillä."]
    assert chunks[0].index == 0


def test_long_text_overlaps_and_covers_everything():
    words = [f"sana{i}" for i in range(400)]
    chunks = chunk_text("a.txt", " ".join(words), size=200, overlap=50)
    assert len(chunks) > 1
    assert all(len(c.text) <= 200 for c in chunks)
    assert [c.index for c in chunks] == list(range(len(chunks)))
    joined = " ".join(c.text for c in chunks)
    assert all(w in joined for w in words)
    # Consecutive chunks share text because of the overlap.
    assert chunks[0].text.split()[-1] in chunks[1].text


def test_empty_text_gives_no_chunks():
    assert chunk_text("a.txt", "   \n ") == []


@pytest.mark.parametrize("size, overlap", [(0, 0), (100, 100), (100, -1)])
def test_invalid_arguments(size, overlap):
    with pytest.raises(ValueError):
        chunk_text("a.txt", "teksti", size=size, overlap=overlap)
