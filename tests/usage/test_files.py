"""The example files in the docs are valid and mean the same thing in every format."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pytest

from bmac import Bookmark, check, read_file
from bmac.cli import main
from tests.usage.conftest import FILES


@pytest.mark.parametrize("name", ["bookmarks.json", "bookmarks.toml"])
def test_every_format_describes_the_same_bookmarks(name: str) -> None:
    assert read_file(FILES / name) == read_file(FILES / "bookmarks.yaml")


def test_example_is_valid() -> None:
    assert check(read_file(FILES / "bookmarks.yaml")) == ()


@pytest.mark.usefixtures("workdir")
@pytest.mark.parametrize(
    "name",
    [
        "invalid",
        "duplicates",
        "https-only",
        "team-rules",
        "descriptions",
        "same-page",
        "folder-rules",
        "strict-folder",
    ],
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


def test_the_example_of_values_is_read_as_the_reference_says() -> None:
    model = read_file(FILES / "values.yaml")
    assert check(model) == ()
    assert model.items == (
        Bookmark(
            title="2024",
            url="https://example.org/2024",
            add_date=datetime(2024, 5, 1, 10, tzinfo=UTC),
            last_modified=datetime(2024, 6, 1, tzinfo=UTC),
            tags=("report",),
            description="What we did in 2024",
            attrs={"SHORTCUTURL": "report"},
        ),
        Bookmark(title="description", url="https://example.org/description"),
        Bookmark(title="2025", url="https://example.org/2025"),
    )


def test_the_example_of_a_layout_gives_the_file_that_the_guide_shows(workdir: Path) -> None:
    assert main(["fmt", "untidy.yaml"]) == 0
    tidy = (FILES / "tidy.yaml").read_text(encoding="utf-8")
    assert (workdir / "untidy.yaml").read_text(encoding="utf-8") == tidy


@pytest.mark.usefixtures("workdir")
@pytest.mark.parametrize("name", ["bookmarks.yaml", "split/bookmarks.yaml"])
def test_another_format_has_the_same_bookmarks_and_settings(name: str) -> None:
    """The guide says so, also for a file that includes others."""
    assert main(["convert", name, "switched.json"]) == 0
    assert read_file(Path("switched.json")) == read_file(Path(name))
