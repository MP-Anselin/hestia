from pathlib import Path

from home_ai.rag.documents import iter_documents, parse_document


def test_header_sets_title_space_and_language() -> None:
    raw = "---\ntitle: Gas bill\nspace: household\nlanguage: en\n---\nTotal: 10 euros\n"
    doc = parse_document(raw, path=Path("x/gas.md"))
    assert (doc.title, doc.space, doc.language) == ("Gas bill", "household", "en")
    assert doc.text == "Total: 10 euros"


def test_without_header_space_comes_from_folder() -> None:
    doc = parse_document("Just a note.", path=Path("travel/packing_list.txt"))
    assert doc.space == "travel"
    assert doc.title == "packing_list"
    assert doc.language == "unknown"


def test_iter_documents_skips_unsupported_files(tmp_path: Path) -> None:
    (tmp_path / "notes").mkdir()
    (tmp_path / "notes" / "a.md").write_text("alpha", encoding="utf-8")
    (tmp_path / "notes" / "b.pdf").write_bytes(b"%PDF")
    docs = list(iter_documents(tmp_path))
    assert [d.path for d in docs] == ["notes/a.md"]


def test_checksum_changes_with_text() -> None:
    a = parse_document("one", path=Path("s/a.md"))
    b = parse_document("two", path=Path("s/a.md"))
    assert a.checksum != b.checksum
