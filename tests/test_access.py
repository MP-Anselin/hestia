import json
from pathlib import Path

import pytest

from home_ai.rag.access import DEMO_POLICY, AccessDeniedError, AccessPolicy


def test_user_sees_only_granted_spaces() -> None:
    assert DEMO_POLICY.spaces_for("guest") == frozenset({"family"})


def test_unknown_user_is_refused() -> None:
    with pytest.raises(AccessDeniedError, match="unknown user"):
        DEMO_POLICY.spaces_for("mallory")


def test_requesting_a_forbidden_space_is_refused() -> None:
    with pytest.raises(AccessDeniedError, match="school"):
        DEMO_POLICY.resolve("alex", frozenset({"household", "school"}))


def test_requesting_a_subset_is_allowed() -> None:
    assert DEMO_POLICY.resolve("alex", frozenset({"travel"})) == frozenset({"travel"})


def test_policy_loads_from_json(tmp_path: Path) -> None:
    path = tmp_path / "access.json"
    path.write_text(json.dumps({"kim": ["school"]}), encoding="utf-8")
    assert AccessPolicy.from_file(path).spaces_for("kim") == frozenset({"school"})
