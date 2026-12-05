
import pytest

from app.ingestion.chunker import TextChunker


@pytest.fixture
def chunker():
    return TextChunker(
        chunk_size=100,
        chunk_overlap=20
    )


def test_chunker_initialization():

    chunker = TextChunker(
        chunk_size=500,
        chunk_overlap=100
    )

    assert chunker.chunk_size == 500
    assert chunker.chunk_overlap == 100


def test_invalid_chunk_size():

    with pytest.raises(ValueError):
        TextChunker(chunk_size=0, chunk_overlap=0)


def test_invalid_chunk_overlap():

    with pytest.raises(ValueError):
        TextChunker(chunk_size=100, chunk_overlap=100)


def test_split_text_returns_chunks(chunker):

    text = (
        "Python is a programming language. "
        "It is widely used in machine learning. "
        "Python supports object-oriented programming. "
    ) * 5

    chunks = chunker._split_text(text)

    assert len(chunks) > 1
    assert all(isinstance(chunk, str) for chunk in chunks)


def test_chunk_size_is_respected(chunker):

    text = "Python programming is useful. " * 20

    chunks = chunker._split_text(text)

    assert all(len(chunk) <= 100 for chunk in chunks)


def test_empty_text_returns_empty_list(chunker):

    assert chunker._split_text("") == []
    assert chunker._split_text("   ") == []


def test_chunk_pages_preserves_metadata(chunker):

    pages = [
        {
            "document_name": "python.pdf",
            "page_number": 2,
            "text": "Python is a programming language. " * 10
        }
    ]

    chunks = chunker.chunk_pages(pages)

    assert len(chunks) > 0

    for chunk in chunks:
        assert chunk["document_name"] == "python.pdf"
        assert chunk["page_number"] == 2
        assert "chunk_id" in chunk
        assert "chunk_index" in chunk
        assert "text" in chunk


def test_chunk_ids_are_deterministic(chunker):

    pages = [
        {
            "document_name": "python.pdf",
            "page_number": 1,
            "text": "Python is useful. " * 15
        }
    ]

    first_result = chunker.chunk_pages(pages)
    second_result = chunker.chunk_pages(pages)

    first_ids = [
        chunk["chunk_id"]
        for chunk in first_result
    ]

    second_ids = [
        chunk["chunk_id"]
        for chunk in second_result
    ]

    assert first_ids == second_ids


def test_chunk_indexes_start_from_zero(chunker):

    pages = [
        {
            "document_name": "python.pdf",
            "page_number": 1,
            "text": "Python is useful. " * 15
        }
    ]

    chunks = chunker.chunk_pages(pages)

    indexes = [
        chunk["chunk_index"]
        for chunk in chunks
    ]

    assert indexes == list(range(len(chunks)))
