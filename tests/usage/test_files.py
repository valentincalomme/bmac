"""The example files in the docs are valid and mean the same thing in every format."""

from __future__ import annotations

from pathlib import Path

import pytest

from bmac import Folder, Item, Separator, check, read_file
from bmac.cli import main
from tests.usage.conftest import FILES


@pytest.mark.parametrize("name", ["bookmarks.json", "bookmarks.toml"])
def test_every_format_describes_the_same_bookmarks(name: str) -> None:
    assert read_file(FILES / name) == read_file(FILES / "bookmarks.yaml")


def test_example_is_valid() -> None:
    assert check(read_file(FILES / "bookmarks.yaml")) == ()


def test_invalid_example_prints_the_documented_errors(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main(["validate", str(FILES / "invalid.yaml")]) == 1
    expected = (FILES / "invalid.txt").read_text(encoding="utf-8")
    assert capsys.readouterr().err == expected


def test_example_builds_the_documented_html(workdir: Path) -> None:
    assert main(["build", "bookmarks.yaml", "-o", "built.html"]) == 0
    expected = (FILES / "bookmarks.html").read_text(encoding="utf-8")
    assert Path("built.html").read_text(encoding="utf-8") == expected


def _without_separators(items: tuple[Item, ...]) -> tuple[Item, ...]:
    kept: list[Item] = []
    for item in items:
        if isinstance(item, Folder):
            kept.append(item.model_copy(update={"items": _without_separators(item.items)}))
        elif not isinstance(item, Separator):
            kept.append(item)
    return tuple(kept)


def test_flat_example_matches_the_nested_one_without_separators() -> None:
    nested = read_file(FILES / "bookmarks.yaml")
    expected = nested.model_copy(update={"items": _without_separators(nested.items)})
    assert read_file(FILES / "flat.yaml") == expected
