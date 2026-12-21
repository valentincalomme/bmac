"""Reading browser exports: real-world shapes, leniency, and located errors."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pytest

from bmac import (
    Bookmark,
    Folder,
    FormatError,
    HtmlReader,
    HtmlWriter,
    Separator,
    ValidationError,
)

FIXTURES = Path(__file__).parent / "fixtures"


def _read(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


def test_chrome_export() -> None:
    model = HtmlReader().read(_read("chrome.html"))
    assert model.title == "Bookmarks"
    bar, search = model.items
    assert isinstance(bar, Folder)
    assert bar.title == "Bookmarks bar"
    assert bar.toolbar
    assert bar.add_date == datetime.fromtimestamp(1700000000, tz=UTC)
    python, docs = bar.items
    assert isinstance(python, Bookmark)
    assert python.url == "https://www.python.org/"
    assert python.icon == "data:image/png;base64,iVBORw0KGgo="
    assert isinstance(docs, Folder)
    assert [b.title for b in docs.items if isinstance(b, Bookmark)] == [
        "Python 3 documentation",
        "Welcome to Pydantic - Pydantic",
    ]
    assert search == Bookmark(
        title='Search "results" & more',
        url="https://example.com/?q=a&b=c",
        add_date=datetime.fromtimestamp(1700000006, tz=UTC),
    )


def test_firefox_export() -> None:
    model = HtmlReader().read(_read("firefox.html"))
    assert model.title == "Bookmarks Menu"
    mozilla, separator, example, toolbar, other = model.items
    assert isinstance(mozilla, Folder)
    help_link = mozilla.items[0]
    assert isinstance(help_link, Bookmark)
    assert help_link.attrs == {"ICON_URI": "https://support.mozilla.org/favicon.ico"}
    assert separator == Separator()
    assert isinstance(example, Bookmark)
    assert example.tags == ("demo", "example")
    assert example.description == "A bookmark with a description"
    assert example.attrs == {"SHORTCUTURL": "ex"}
    assert isinstance(toolbar, Folder)
    assert toolbar.toolbar
    assert toolbar.description is not None
    assert toolbar.description.startswith("Add bookmarks")
    assert isinstance(other, Folder)
    assert other.attrs == {"UNFILED_BOOKMARKS_FOLDER": "true"}


@pytest.mark.parametrize("name", ["chrome.html", "firefox.html"])
def test_fixtures_survive_a_rebuild(name: str) -> None:
    model = HtmlReader().read(_read(name))
    assert HtmlReader().read(HtmlWriter().write(model)) == model


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("1700000000", datetime.fromtimestamp(1700000000, tz=UTC)),
        ("1700000000000", datetime.fromtimestamp(1700000000, tz=UTC)),
        ("1700000000000000", datetime.fromtimestamp(1700000000, tz=UTC)),
        ("0", None),
        ("garbage", None),
    ],
)
def test_timestamps_in_seconds_ms_or_us(raw: str, expected: datetime | None) -> None:
    html = f'<DL><p><DT><A HREF="https://a.example" ADD_DATE="{raw}">A</A></DL>'
    bookmark = HtmlReader().read(html).items[0]
    assert isinstance(bookmark, Bookmark)
    assert bookmark.add_date == expected


def test_lowercase_tags_and_missing_paragraphs() -> None:
    html = '<dl><dt><h3>F</h3><dl><dt><a href="https://a.example">A</a></dl></dl>'
    assert HtmlReader().read(html).items == (
        Folder(title="F", items=(Bookmark(title="A", url="https://a.example"),)),
    )


def test_not_a_bookmark_file() -> None:
    with pytest.raises(FormatError):
        HtmlReader().read("<html><body>hello</body></html>")


def test_invalid_bookmark_is_located() -> None:
    html = "<DL><p><DT><H3>F</H3><DL><p><DT><A>no link</A></DL></DL>"
    with pytest.raises(ValidationError) as caught:
        HtmlReader().read(html)
    assert caught.value.issues[0].path == "items[0].items[0].url"
