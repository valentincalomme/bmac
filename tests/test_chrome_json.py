"""Reading Chrome's internal Bookmarks file."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from bmac import (
    Bookmark,
    Folder,
    FormatError,
    HtmlReader,
    HtmlWriter,
    UnsupportedFormatError,
    ValidationError,
    YamlFormat,
    read_file,
)
from bmac.cli import main
from bmac.formats._chrome_json import ChromeJsonReader

FIXTURE = Path(__file__).parent / "fixtures" / "chrome-bookmarks.json"


def _chrome_time(microseconds: int) -> datetime:
    return datetime(1601, 1, 1, tzinfo=UTC) + timedelta(microseconds=microseconds)


def test_roots_become_top_level_folders() -> None:
    model = ChromeJsonReader().read(FIXTURE.read_text(encoding="utf-8"))
    bar, other = model.items  # the empty "Mobile bookmarks" root is left out
    assert isinstance(bar, Folder)
    assert bar.title == "Bookmarks bar"
    assert bar.toolbar
    assert isinstance(other, Folder)
    assert other.title == "Other bookmarks"
    assert not other.toolbar
    assert other.last_modified is None


def test_bookmarks_folders_and_times() -> None:
    bar = ChromeJsonReader().read(FIXTURE.read_text(encoding="utf-8")).items[0]
    assert isinstance(bar, Folder)
    python, docs = bar.items
    assert python == Bookmark(
        title="Welcome to Python.org",
        url="https://www.python.org/",
        add_date=_chrome_time(13345000000000000),
    )
    assert isinstance(docs, Folder)
    assert docs.last_modified == _chrome_time(13345000001000000)
    assert [b.title for b in docs.items if isinstance(b, Bookmark)] == ["Python 3 documentation"]


def test_through_yaml_and_html_keeps_the_tree(tmp_path: Path) -> None:
    model = read_file(FIXTURE, "chrome-json")
    via_yaml = YamlFormat().read(YamlFormat().write(model))
    assert HtmlReader().read(HtmlWriter().write(via_yaml)) == model


def _with_children(children: str) -> str:
    """A Bookmarks file whose only folder has these children."""
    return f'{{"roots": {{"other": {{"type": "folder", "name": "O", "children": {children}}}}}}}'


def test_convert_with_from(tmp_path: Path) -> None:
    profile_file = tmp_path / "Bookmarks"  # no extension, as in a Chrome profile
    profile_file.write_text(FIXTURE.read_text(encoding="utf-8"))
    out = tmp_path / "bookmarks.yaml"
    assert main(["convert", "--from", "chrome-json", str(profile_file), str(out)]) == 0
    assert "Bookmarks bar" in out.read_text(encoding="utf-8")
    assert main(["convert", str(profile_file), str(out)]) == 1  # extension doesn't say


@pytest.mark.parametrize(
    ("text", "error"),
    [
        ("not json", FormatError),
        ('{"roots": 3}', FormatError),
        ('{"version": 1}', FormatError),
        (_with_children('[{"type": "url", "name": "x", "url": "nope"}]'), ValidationError),
        (_with_children('[{"type": "weird"}]'), ValidationError),
        (_with_children("3"), ValidationError),
    ],
)
def test_bad_files(text: str, error: type[Exception]) -> None:
    with pytest.raises(error):
        ChromeJsonReader().read(text)


def test_bad_bookmark_is_located() -> None:
    text = _with_children('[{"type": "url", "name": "x", "url": "nope"}]')
    with pytest.raises(ValidationError) as caught:
        ChromeJsonReader().read(text)
    assert caught.value.issues[0].path == "roots.other.children[0].url"


def test_unknown_named_format() -> None:
    with pytest.raises(UnsupportedFormatError, match="chrome-json"):
        read_file(FIXTURE, "opera")
