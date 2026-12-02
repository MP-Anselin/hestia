from pathlib import Path

import pytest

from home_ai.cli import main


def test_end_to_end_generate_ingest_search(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    demo, db = tmp_path / "demo", tmp_path / "index.sqlite"
    assert main(["generate", "--out", str(demo)]) == 0
    assert main(["ingest", str(demo), "--db", str(db)]) == 0
    capsys.readouterr()

    assert main(["search", "lisbon hotel", "--user", "alex", "--db", str(db)]) == 0
    out = capsys.readouterr().out
    assert out.startswith("1. [travel] Lisbon trip itinerary")


def test_search_refuses_forbidden_space(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    demo, db = tmp_path / "demo", tmp_path / "index.sqlite"
    main(["generate", "--out", str(demo)])
    main(["ingest", str(demo), "--db", str(db)])
    code = main(["search", "trip", "--user", "alex", "--space", "school", "--db", str(db)])
    assert code == 3
    assert "access denied" in capsys.readouterr().err


def test_search_without_index_explains(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code = main(["search", "bill", "--user", "alex", "--db", str(tmp_path / "none.sqlite")])
    assert code == 2
    assert "run 'ingest' first" in capsys.readouterr().err


def test_route_prints_target_and_reasons(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["route", "Translate this poem into French"]) == 0
    out = capsys.readouterr().out
    assert "target: cloud" in out
    assert "translate" in out
