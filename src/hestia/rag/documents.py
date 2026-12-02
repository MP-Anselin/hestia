"""Loading documents from disk.

A document is a ``.md`` or ``.txt`` file. An optional header block between two
``---`` lines gives its title, space and language. Without a header, the space
is the name of the folder that holds the file and the title is the file name.
"""

from __future__ import annotations

import hashlib
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

SUPPORTED_SUFFIXES = frozenset({".md", ".txt"})


@dataclass(frozen=True)
class Document:
    path: str
    title: str
    space: str
    language: str
    text: str

    @property
    def checksum(self) -> str:
        return hashlib.sha256(self.text.encode("utf-8")).hexdigest()


def parse_document(raw: str, *, path: Path) -> Document:
    """Split an optional header from the body and build a :class:`Document`."""
    meta: dict[str, str] = {}
    body = raw
    if raw.startswith("---\n"):
        end = raw.find("\n---\n", 4)
        if end != -1:
            for line in raw[4:end].splitlines():
                key, sep, value = line.partition(":")
                if sep:
                    meta[key.strip().lower()] = value.strip()
            body = raw[end + len("\n---\n") :]
    return Document(
        path=path.as_posix(),
        title=meta.get("title") or path.stem,
        space=meta.get("space") or path.parent.name,
        language=meta.get("language", "unknown"),
        text=body.strip(),
    )


def iter_documents(root: Path) -> Iterator[Document]:
    """Yield every supported document under ``root``, in a stable order."""
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.suffix.lower() in SUPPORTED_SUFFIXES:
            yield parse_document(path.read_text(encoding="utf-8"), path=path.relative_to(root))
