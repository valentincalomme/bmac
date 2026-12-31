"""Netscape HTML output: golden file, determinism, escaping, attributes."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pydantic
import pytest

from bmac import Bookmark, BookmarkFile, Folder, HtmlWriter, wrap_in_folder
from tests.conftest import Load

GOLDEN = Path(__file__).parent / "golden"


def test_golden_file(load: Load) -> None:
    model = load((GOLDEN / "simple.yaml").read_text(encoding="utf-8"))
    expected = (GOLDEN / "simple.html").read_text(encoding="utf-8")
    assert HtmlWriter().write(model) == expected


def test_output_is_deterministic(load: Load) -> None:
    source = (GOLDEN / "simple.yaml").read_text(encoding="utf-8")
    assert HtmlWriter().write(load(source)) == HtmlWriter().write(load(source))


def test_text_and_attributes_are_escaped() -> None:
    model = BookmarkFile(
        title="A & B",
        items=(Bookmark(title="<b>x</b>", url='https://e.example/?a=1&b="2"'),),
    )
    html = HtmlWriter().write(model)
    assert "<TITLE>A &amp; B</TITLE>" in html
    assert "&lt;b&gt;x&lt;/b&gt;" in html
    assert 'HREF="https://e.example/?a=1&amp;b=&quot;2&quot;"' in html


def test_dates_icons_tags_and_preserved_attrs() -> None:
    when = datetime(2024, 1, 1, tzinfo=UTC)
    model = BookmarkFile(
        items=(
            Folder(
                title="F",
                add_date=when,
                items=(
                    Bookmark(
                        title="B",
                        url="https://b.example",
                        add_date=when,
                        icon="data:image/png;base64,AA==",
                        tags=("x", "y"),
                        attrs={"shortcuturl": "b"},
                    ),
                ),
            ),
        )
    )
    html = HtmlWriter().write(model)
    assert '<H3 ADD_DATE="1704067200">F</H3>' in html
    assert (
        '<A HREF="https://b.example" ADD_DATE="1704067200" ICON="data:image/png;base64,AA==" '
        'TAGS="x,y" SHORTCUTURL="b">B</A>'
    ) in html


def test_wrap_in_folder_nests_everything() -> None:
    model = BookmarkFile(items=(Bookmark(title="B", url="https://b.example"),))
    wrapped = wrap_in_folder(model, "Team")
    assert wrapped.items == (Folder(title="Team", items=model.items),)


@pytest.mark.parametrize("name", ["X><SCRIPT", "A B", 'A"B', "A'B", "A/B", "A=B", "A\x00", ""])
def test_attribute_names_cannot_add_html(name: str) -> None:
    """Values are escaped, but HTML has no way to escape a name."""
    with pytest.raises(pydantic.ValidationError, match="attrs cannot use"):
        Bookmark(title="A", url="https://a.example", attrs={name: "y"})


def test_wrap_in_folder_takes_the_toolbar_away() -> None:
    """Only a top-level folder can be the toolbar, so bmac would refuse its own output."""
    bookmark = Bookmark(title="B", url="https://b.example")
    model = BookmarkFile(items=(Folder(title="Bar", toolbar=True, items=(bookmark,)),))
    wrapped = wrap_in_folder(model, "Team")
    assert wrapped.items == (Folder(title="Team", items=(Folder(title="Bar", items=(bookmark,)),)),)
