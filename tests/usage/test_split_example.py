"""The examples of split files in the docs give what the guide says."""

from __future__ import annotations

from bmac import Bookmark, Folder, check, read_file
from tests.usage.conftest import FILES


def test_split_example_matches_the_single_file() -> None:
    assert read_file(FILES / "split" / "bookmarks.yaml") == read_file(FILES / "bookmarks.yaml")


def test_pattern_example_includes_every_file_in_the_folder() -> None:
    bookmarks = read_file(FILES / "pattern" / "bookmarks.yaml")
    assert check(bookmarks) == ()
    titles = [item.title for item in bookmarks.items if isinstance(item, Bookmark)]
    assert titles == ["Pydantic", "uv", "MDN"]


def test_one_file_per_folder_example_has_a_folder_named_by_the_file() -> None:
    bookmarks = read_file(FILES / "folders" / "bookmarks.yaml")
    assert check(bookmarks) == ()
    assert bookmarks.items == (
        Folder(
            title="Python",
            items=(
                Bookmark(title="Pydantic", url="https://docs.pydantic.dev"),
                Bookmark(title="uv", url="https://docs.astral.sh/uv"),
            ),
        ),
        Bookmark(title="Python Package Index", url="https://pypi.org"),
    )


def test_pattern_example_with_as_folder_has_a_folder_for_each_file() -> None:
    bookmarks = read_file(FILES / "pattern" / "folders.yaml")
    assert check(bookmarks) == ()
    titles = [item.title for item in bookmarks.items if isinstance(item, Folder)]
    assert titles == ["Python", "Web"]


def test_flat_part_example_puts_its_folders_inside_work() -> None:
    bookmarks = read_file(FILES / "flat-part" / "bookmarks.yaml")
    assert check(bookmarks) == ()
    uv = Bookmark(title="uv", url="https://docs.astral.sh/uv")
    pydantic = Bookmark(title="Pydantic", url="https://docs.pydantic.dev")
    python = Folder(title="Python", items=(pydantic, Folder(title="Tooling", items=(uv,))))
    assert bookmarks.items[0] == Folder(title="Work", items=(python,))
