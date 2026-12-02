from collections.abc import Iterator
from pathlib import Path

import pytest

from hestia.fixtures import generate
from hestia.rag.documents import iter_documents
from hestia.rag.index import DocumentIndex


@pytest.fixture
def demo_dir(tmp_path: Path) -> Path:
    out = tmp_path / "demo"
    generate(out)
    return out


@pytest.fixture
def demo_index(demo_dir: Path) -> Iterator[DocumentIndex]:
    with DocumentIndex() as index:
        index.ingest(iter_documents(demo_dir))
        yield index
