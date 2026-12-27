"""The split-files example in the docs describes the single-file example's bookmarks."""

from __future__ import annotations

from bmac import read_file
from tests.usage.conftest import FILES


def test_split_example_matches_the_single_file() -> None:
    assert read_file(FILES / "split" / "bookmarks.yaml") == read_file(FILES / "bookmarks.yaml")
