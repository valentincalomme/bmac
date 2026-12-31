"""The split-files example in the docs describes the single-file example's bookmarks."""

from __future__ import annotations

from bmac import Bookmark, check, read_file
from tests.usage.conftest import FILES


def test_split_example_matches_the_single_file() -> None:
    assert read_file(FILES / "split" / "bookmarks.yaml") == read_file(FILES / "bookmarks.yaml")


def test_pattern_example_includes_every_file_in_the_folder() -> None:
    bookmarks = read_file(FILES / "pattern" / "bookmarks.yaml")
    assert check(bookmarks) == ()
    titles = [item.title for item in bookmarks.items if isinstance(item, Bookmark)]
    assert titles == ["Pydantic", "uv", "MDN"]
