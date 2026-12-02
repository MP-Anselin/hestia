from collections.abc import Iterator
from pathlib import Path

import pytest

from home_ai.fixtures import generate
from home_ai.rag.documents import iter_documents
from home_ai.rag.index import DocumentIndex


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
