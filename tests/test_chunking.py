import pytest

from home_ai.rag.chunking import chunk_text


def test_short_text_is_one_chunk() -> None:
    assert chunk_text("Hello.\n\nWorld.", max_chars=100) == ["Hello.\n\nWorld."]


def test_paragraphs_are_grouped_up_to_the_limit() -> None:
    text = "\n\n".join(["a" * 30, "b" * 30, "c" * 30])
    chunks = chunk_text(text, max_chars=65)
    assert chunks == ["a" * 30 + "\n\n" + "b" * 30, "c" * 30]


def test_long_paragraph_is_cut_on_words() -> None:
    text = " ".join(["word"] * 50)
    chunks = chunk_text(text, max_chars=40)
    assert all(len(c) <= 40 for c in chunks)
    assert " ".join(chunks) == text


def test_empty_text_gives_no_chunks() -> None:
    assert chunk_text("   \n\n  ") == []


def test_invalid_limit_is_rejected() -> None:
    with pytest.raises(ValueError, match="positive"):
        chunk_text("x", max_chars=0)
