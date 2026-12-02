from pathlib import Path

from home_ai.fixtures import DOCUMENTS, generate


def test_generate_writes_one_file_per_document(tmp_path: Path) -> None:
    paths = generate(tmp_path)
    assert len(paths) == len(DOCUMENTS)
    assert all(path.is_file() for path in paths)


def test_documents_are_grouped_by_space(tmp_path: Path) -> None:
    generate(tmp_path)
    spaces = {path.name for path in tmp_path.iterdir() if path.is_dir()}
    assert spaces == {"household", "school", "travel", "family"}


def test_generate_is_deterministic(tmp_path: Path) -> None:
    first = [p.read_text(encoding="utf-8") for p in generate(tmp_path / "a")]
    second = [p.read_text(encoding="utf-8") for p in generate(tmp_path / "b")]
    assert first == second


def test_fixtures_cover_three_languages() -> None:
    assert {doc.language for doc in DOCUMENTS} == {"en", "es", "ca"}


def test_rendered_document_has_header() -> None:
    text = DOCUMENTS[0].render()
    assert text.startswith("---\ntitle: ")
    assert f"space: {DOCUMENTS[0].space}\n" in text
