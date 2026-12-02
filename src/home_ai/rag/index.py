"""SQLite FTS5 index with search restricted to the spaces a user may read."""

from __future__ import annotations

import re
import sqlite3
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from home_ai.rag.access import AccessPolicy
from home_ai.rag.chunking import DEFAULT_MAX_CHARS, chunk_text
from home_ai.rag.documents import Document

_SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY,
    path TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    space TEXT NOT NULL,
    language TEXT NOT NULL,
    checksum TEXT NOT NULL
);
CREATE VIRTUAL TABLE IF NOT EXISTS chunks USING fts5(
    text,
    title,
    space UNINDEXED,
    document_id UNINDEXED,
    position UNINDEXED,
    tokenize = 'unicode61 remove_diacritics 2'
);
"""

# Common words in English, Spanish and Catalan that carry no search signal.
_STOPWORDS = frozenset(
    """
    a an and are at be by do does for from how i in is it my of on or our the this to was
    what when where which who why will with
    al con cual cuando cuanto de del el en es la las lo los mi nuestra para por que se su un
    una y
    amb als com d el els i l la les meu per quan quant què un una
    """.split()  # noqa: SIM905 (a word block is easier to read than a long list)
)
_WORD = re.compile(r"\w+", re.UNICODE)


@dataclass(frozen=True)
class SearchHit:
    title: str
    space: str
    path: str
    text: str
    score: float


@dataclass(frozen=True)
class IngestReport:
    added: int = 0
    updated: int = 0
    unchanged: int = 0
    chunks: int = 0


def build_match_query(query: str) -> str | None:
    """Turn free text into a safe FTS5 query: quoted terms joined by OR.

    Terms of four letters or more also match as prefixes, so "bill" finds
    "bills" and "factura" finds "facturas". Returns None when nothing is left.
    """
    terms: list[str] = []
    for word in _WORD.findall(query.lower()):
        if len(word) < 2 or word in _STOPWORDS or word in terms:
            continue
        terms.append(word)
    if not terms:
        return None
    return " OR ".join(f'"{t}"*' if len(t) >= 4 else f'"{t}"' for t in terms)


class DocumentIndex:
    """A small document index stored in one SQLite file (or in memory)."""

    def __init__(self, path: Path | str = ":memory:", *, max_chars: int = DEFAULT_MAX_CHARS):
        self._conn = sqlite3.connect(str(path))
        self._conn.executescript(_SCHEMA)
        self._max_chars = max_chars

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> DocumentIndex:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def ingest(self, documents: Iterable[Document]) -> IngestReport:
        """Add or refresh documents. Unchanged documents are skipped."""
        added = updated = unchanged = chunk_count = 0
        with self._conn:
            for doc in documents:
                row = self._conn.execute(
                    "SELECT id, checksum FROM documents WHERE path = ?", (doc.path,)
                ).fetchone()
                if row is not None and row[1] == doc.checksum:
                    unchanged += 1
                    continue
                if row is not None:
                    self._conn.execute("DELETE FROM chunks WHERE document_id = ?", (row[0],))
                    self._conn.execute("DELETE FROM documents WHERE id = ?", (row[0],))
                    updated += 1
                else:
                    added += 1
                cursor = self._conn.execute(
                    "INSERT INTO documents (path, title, space, language, checksum)"
                    " VALUES (?, ?, ?, ?, ?)",
                    (doc.path, doc.title, doc.space, doc.language, doc.checksum),
                )
                doc_id = cursor.lastrowid
                for position, chunk in enumerate(chunk_text(doc.text, self._max_chars)):
                    self._conn.execute(
                        "INSERT INTO chunks (text, title, space, document_id, position)"
                        " VALUES (?, ?, ?, ?, ?)",
                        (chunk, doc.title, doc.space, doc_id, position),
                    )
                    chunk_count += 1
        return IngestReport(added, updated, unchanged, chunk_count)

    def spaces(self) -> list[str]:
        rows = self._conn.execute("SELECT DISTINCT space FROM documents ORDER BY space")
        return [row[0] for row in rows]

    def search(
        self,
        query: str,
        *,
        user: str,
        policy: AccessPolicy,
        spaces: frozenset[str] | None = None,
        limit: int = 5,
    ) -> list[SearchHit]:
        """Rank documents for ``query`` within the spaces ``user`` may read.

        The space filter is applied inside the SQL query, so chunks from other
        spaces are never read. A document is ranked by its best chunk, title
        included. The excerpt shown is the chunk whose own text matches best,
        or the document's first chunk when only the title matched. Without
        this, a short chunk that only shares the document title would be
        shown instead of the passage that holds the answer.
        """
        allowed = policy.resolve(user, spaces)
        match = build_match_query(query)
        if match is None or not allowed or limit <= 0:
            return []
        placeholders = ", ".join("?" for _ in allowed)
        rows = self._conn.execute(
            f"""
            SELECT d.title, d.space, d.path, c.text, c.position,
                   bm25(chunks, 1.0, 2.0) AS score,
                   bm25(chunks, 1.0, 0.0) AS body_score
            FROM chunks AS c
            JOIN documents AS d ON d.id = c.document_id
            WHERE chunks MATCH ? AND c.space IN ({placeholders})
            """,
            (match, *sorted(allowed)),
        ).fetchall()

        # Per document: best overall score, and the best excerpt.
        # bm25() is lower-is-better (negative); 0.0 means "no match in that column".
        best_score: dict[str, float] = {}
        excerpt: dict[str, tuple[float, int, str]] = {}
        meta: dict[str, tuple[str, str]] = {}
        for title, space, path, text, position, score, body_score in rows:
            meta[path] = (title, space)
            best_score[path] = min(score, best_score.get(path, 0.0))
            candidate = (body_score, int(position), text)
            if path not in excerpt or candidate[:2] < excerpt[path][:2]:
                excerpt[path] = candidate

        ranked = sorted(best_score, key=lambda path: (best_score[path], path))[:limit]
        return [
            SearchHit(*meta[path], path, excerpt[path][2], round(-best_score[path], 3))
            for path in ranked
        ]
