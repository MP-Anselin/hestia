from pathlib import Path

import pytest

from home_ai.rag.access import DEMO_POLICY, AccessDeniedError
from home_ai.rag.documents import Document, iter_documents
from home_ai.rag.index import DocumentIndex, build_match_query


def test_match_query_quotes_terms_and_drops_stopwords() -> None:
    assert build_match_query("What is the water bill?") == '"water"* OR "bill"*'


def test_match_query_neutralises_fts_syntax() -> None:
    assert build_match_query('bill" OR NEAR(') == '"bill"* OR "near"*'


def test_match_query_of_only_stopwords_is_none() -> None:
    assert build_match_query("what is the") is None


def test_finds_the_water_bill_in_catalan(demo_index: DocumentIndex) -> None:
    hits = demo_index.search("water bill", user="alex", policy=DEMO_POLICY)
    assert hits[0].path == "household/water_bill_2026_10_ca.md"


def test_finds_spanish_text_without_accents(demo_index: DocumentIndex) -> None:
    hits = demo_index.search("poliza equipaje", user="alex", policy=DEMO_POLICY)
    assert hits[0].path == "travel/travel_insurance_es.md"


def test_user_never_sees_other_spaces(demo_index: DocumentIndex) -> None:
    hits = demo_index.search("school trip museum", user="alex", policy=DEMO_POLICY)
    assert hits
    assert all(hit.space in {"household", "family", "travel"} for hit in hits)


def test_same_query_reaches_school_for_sam(demo_index: DocumentIndex) -> None:
    hits = demo_index.search("school trip museum", user="sam", policy=DEMO_POLICY)
    assert hits[0].path == "school/school_trip_authorisation_ca.md"


def test_guest_only_sees_family_space(demo_index: DocumentIndex) -> None:
    hits = demo_index.search("bill pizza", user="guest", policy=DEMO_POLICY)
    assert {hit.space for hit in hits} == {"family"}


def test_forbidden_space_request_raises(demo_index: DocumentIndex) -> None:
    with pytest.raises(AccessDeniedError):
        demo_index.search(
            "calendar", user="guest", policy=DEMO_POLICY, spaces=frozenset({"school"})
        )


def test_one_hit_per_document(demo_index: DocumentIndex) -> None:
    hits = demo_index.search("electricity bill", user="sam", policy=DEMO_POLICY, limit=10)
    paths = [hit.path for hit in hits]
    assert len(paths) == len(set(paths))


def test_reingest_skips_unchanged_and_updates_changed(demo_dir: Path) -> None:
    with DocumentIndex() as index:
        first = index.ingest(iter_documents(demo_dir))
        again = index.ingest(iter_documents(demo_dir))
        assert (first.added, again.unchanged, again.added) == (11, 11, 0)

        index.ingest([Document("household/note.md", "Note", "household", "en", "garage key")])
        report = index.ingest(
            [Document("household/note.md", "Note", "household", "en", "shed key")]
        )
        assert report.updated == 1
        assert not index.search("garage", user="alex", policy=DEMO_POLICY)
        assert index.search("shed", user="alex", policy=DEMO_POLICY)[0].path == "household/note.md"


def test_index_persists_to_disk(tmp_path: Path, demo_dir: Path) -> None:
    db = tmp_path / "index.sqlite"
    with DocumentIndex(db) as index:
        index.ingest(iter_documents(demo_dir))
    with DocumentIndex(db) as reopened:
        assert reopened.spaces() == ["family", "household", "school", "travel"]


def test_excerpt_is_the_matching_passage_not_a_title_only_match(
    demo_index: DocumentIndex,
) -> None:
    # The Catalan water bill only shares the English title with this query.
    # The excerpt must be its first chunk, which holds the amount, not the
    # shorter closing paragraph that happens to rank higher on the title alone.
    hit = demo_index.search("water bill", user="alex", policy=DEMO_POLICY)[0]
    assert hit.path == "household/water_bill_2026_10_ca.md"
    assert "38,60 euros" in hit.text


def test_excerpt_prefers_the_chunk_whose_text_matches(tmp_path: Path) -> None:
    body = (
        "Opening paragraph about nothing.\n\n"
        + "filler " * 60
        + "\n\nThe garage code is in the drawer."
    )
    doc = Document("household/notes.md", "House notes", "household", "en", body)
    with DocumentIndex(max_chars=80) as index:
        index.ingest([doc])
        hit = index.search("garage", user="alex", policy=DEMO_POLICY)[0]
    assert "garage code" in hit.text
