"""Which user may read which spaces.

The rule is simple and strict: a user only sees the spaces listed for them.
An unknown user sees nothing and gets an error, never an empty result that
could hide a configuration mistake.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path


class AccessDeniedError(PermissionError):
    """Raised when a user is unknown or asks for a space they cannot read."""


@dataclass(frozen=True)
class AccessPolicy:
    grants: Mapping[str, frozenset[str]]

    @classmethod
    def from_dict(cls, data: Mapping[str, list[str]]) -> AccessPolicy:
        return cls({user: frozenset(spaces) for user, spaces in data.items()})

    @classmethod
    def from_file(cls, path: Path) -> AccessPolicy:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError(f"{path}: expected an object mapping users to space lists")
        return cls.from_dict(data)

    def spaces_for(self, user: str) -> frozenset[str]:
        try:
            return self.grants[user]
        except KeyError:
            raise AccessDeniedError(f"unknown user: {user!r}") from None

    def resolve(self, user: str, requested: frozenset[str] | None = None) -> frozenset[str]:
        """Return the spaces a search may use, refusing any space not granted."""
        allowed = self.spaces_for(user)
        if requested is None:
            return allowed
        refused = requested - allowed
        if refused:
            raise AccessDeniedError(f"{user!r} cannot read: {', '.join(sorted(refused))}")
        return requested


# Demo policy for the fictional household. Each adult sees a different set.
DEMO_POLICY = AccessPolicy.from_dict(
    {
        "alex": ["household", "family", "travel"],
        "sam": ["household", "family", "school"],
        "guest": ["family"],
    }
)
