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


@pytest.mark.usefixtures("workdir")
@pytest.mark.parametrize(
    "name", ["invalid", "duplicates", "https-only", "team-rules", "descriptions", "same-page"]
)
def test_refused_examples_print_the_documented_errors(
    capsys: pytest.CaptureFixture[str], name: str
) -> None:
    assert main(["validate", f"{name}.yaml"]) == 1
    expected = (FILES / f"{name}.txt").read_text(encoding="utf-8")
    assert capsys.readouterr().err == expected


def test_example_builds_the_documented_html(workdir: Path) -> None:
    assert main(["build", "bookmarks.yaml", "-o", "built.html"]) == 0
    expected = (FILES / "bookmarks.html").read_text(encoding="utf-8")
    assert Path("built.html").read_text(encoding="utf-8") == expected


def test_the_example_of_one_spelling_gives_the_file_that_the_guide_shows(workdir: Path) -> None:
    assert main(["fmt", "--urls", "spelling.yaml"]) == 0
    fixed = (FILES / "spelling-fixed.yaml").read_text(encoding="utf-8")
    assert (workdir / "spelling.yaml").read_text(encoding="utf-8") == fixed
