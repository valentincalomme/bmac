"""The example files in the docs are valid and mean the same thing in every format."""

from __future__ import annotations

from pathlib import Path

import pytest

from bmac import check, read_file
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


def test_diff_example_prints_the_documented_changes(
    capsys: pytest.CaptureFixture[str],
) -> None:
    old, new = FILES / "last-import.html", FILES / "bookmarks.yaml"
    assert main(["diff", str(old), str(new)]) == 1
    assert capsys.readouterr().out == (FILES / "diff.txt").read_text(encoding="utf-8")
