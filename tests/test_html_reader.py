"""Reading browser exports: real-world shapes, leniency, and located errors."""

from __future__ import annotations

from datetime import UTC, datetime
from html.parser import HTMLParser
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


def test_a_date_of_zero_is_no_date() -> None:
    html = '<DL><p><DT><A HREF="https://a.example" ADD_DATE="0">A</A></DL>'
    assert HtmlReader().read(html).items == (Bookmark(title="A", url="https://a.example"),)


@pytest.mark.parametrize(
    "html",
    [
        pytest.param(
            '<DL><DD>Lost<DT><A HREF="https://a.example">A</A></DL>',
            id="a description that belongs to nothing",
        ),
        pytest.param(
            '<DL><DL><DT><A HREF="https://a.example">A</A></DL></DL>',
            id="a list without a folder title",
        ),
        pytest.param(
            '<DL><DT><A HREF="https://a.example">A</A></DL></DL></DL>',
            id="more lists closed than opened",
        ),
        pytest.param(
            '<DL><DT><A HREF="https://a.example">A</A><p/></DL>',
            id="a tag that closes itself",
        ),
    ],
)
def test_odd_structure_does_not_lose_bookmarks(html: str) -> None:
    assert HtmlReader().read(html).items == (Bookmark(title="A", url="https://a.example"),)


def test_a_separator_inside_a_title_does_not_break_the_file() -> None:
    html = '<DL><DT><A HREF="https://a.example">A<HR>B</A></DL>'
    bookmark, separator = HtmlReader().read(html).items
    assert isinstance(bookmark, Bookmark)
    assert bookmark.url == "https://a.example"
    assert separator == Separator()


def test_html_that_python_cannot_parse_is_a_format_error(monkeypatch: pytest.MonkeyPatch) -> None:
    """Only older Python versions refuse such text, so the refusal is simulated."""

    def refuse(_parser: HTMLParser, _text: str) -> None:
        msg = "unknown status keyword"
        raise AssertionError(msg)

    monkeypatch.setattr(HTMLParser, "feed", refuse)
    with pytest.raises(FormatError, match="unknown status keyword"):
        HtmlReader().read("<![oops[")


def test_a_date_beyond_every_unit_is_left_out() -> None:
    html = f'<DL><p><DT><A HREF="https://a.example" ADD_DATE="{"9" * 40}">A</A></DL>'
    assert HtmlReader().read(html).items == (Bookmark(title="A", url="https://a.example"),)


def test_a_damaged_attribute_is_dropped_and_the_bookmark_stays() -> None:
    """One odd attribute should not stop an import."""
    html = '<DL><p><DT><A HREF="https://a.example" X"Y="1" SHORTCUTURL="a">A</A></DL>'
    [bookmark] = HtmlReader().read(html).items
    assert bookmark == Bookmark(title="A", url="https://a.example", attrs={"SHORTCUTURL": "a"})
