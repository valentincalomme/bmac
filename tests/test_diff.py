"""Comparing two collections by URL."""

from __future__ import annotations

from bmac import ChangeKind, diff
from tests.conftest import Load

OLD = """
items:
  - title: Python
    items:
      - Ruff: https://docs.astral.sh/ruff
      - Old docs: https://docs.python.org/3/
  - Gone: https://gone.example
"""


def _kinds(load: Load, new: str) -> list[tuple[ChangeKind, str]]:
    return [(c.kind, c.url) for c in diff(load(OLD), load(new))]


def test_same_collection_has_no_changes(load: Load) -> None:
    assert diff(load(OLD), load(OLD)) == ()


def test_order_alone_is_not_a_change(load: Load) -> None:
    new = """
items:
  - Gone: https://gone.example
  - title: Python
    items:
      - Old docs: https://docs.python.org/3/
      - Ruff: https://docs.astral.sh/ruff
"""
    assert diff(load(OLD), load(new)) == ()


def test_every_kind_of_change(load: Load) -> None:
    new = """
items:
  - title: Python
    items:
      - Python docs: https://docs.python.org/3/
      - title: Tooling
        items:
          - Ruff: https://docs.astral.sh/ruff
          - uv: https://docs.astral.sh/uv
"""
    changes = diff(load(OLD), load(new))
    assert [str(c) for c in changes] == [
        "+ Python/Tooling: uv <https://docs.astral.sh/uv>",
        "- (top level): Gone <https://gone.example>",
        "~ retitled <https://docs.python.org/3/>: 'Old docs' -> 'Python docs'",
        "~ moved Ruff <https://docs.astral.sh/ruff>: Python -> Python/Tooling",
    ]


def test_moved_and_retitled_at_once(load: Load) -> None:
    new = "items:\n  - Ruff linter: https://docs.astral.sh/ruff\n  - Gone: https://gone.example\n"
    kinds = _kinds(load, new)
    assert (ChangeKind.MOVED, "https://docs.astral.sh/ruff") in kinds
    assert (ChangeKind.RETITLED, "https://docs.astral.sh/ruff") in kinds
    assert (ChangeKind.REMOVED, "https://docs.python.org/3/") in kinds
