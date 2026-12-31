"""The YAML authoring shape: entry kinds, shorthand, and located errors."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from bmac import Bookmark, Folder, FormatError, Item, Separator, ValidationError, YamlFormat
from tests.conftest import Load


def test_entry_kinds_come_from_shape(load: Load) -> None:
    model = load(
        """
title: Mine
items:
  - Short: https://short.example
  - title: Long
    url: https://long.example
    tags: [a, b]
  - ---
  - title: Box
    toolbar: true
    items:
      - Inner: https://inner.example
"""
    )
    assert model.title == "Mine"
    assert model.items == (
        Bookmark(title="Short", url="https://short.example"),
        Bookmark(title="Long", url="https://long.example", tags=("a", "b")),
        Separator(),
        Folder(
            title="Box",
            toolbar=True,
            items=(Bookmark(title="Inner", url="https://inner.example"),),
        ),
    )


def test_numeric_shorthand_title_is_kept_as_text(load: Load) -> None:
    model = load("items:\n  - 2024: https://year.example\n")
    assert model.items == (Bookmark(title="2024", url="https://year.example"),)


def test_naive_dates_are_read_as_utc(load: Load) -> None:
    model = load(
        "items:\n  - {title: A, url: 'https://a.example', add_date: 2024-01-02 03:04:05}\n"
    )
    bookmark = model.items[0]
    assert isinstance(bookmark, Bookmark)
    assert bookmark.add_date == datetime(2024, 1, 2, 3, 4, 5, tzinfo=UTC)


def test_empty_items_key_means_empty_folder(load: Load) -> None:
    model = load("items:\n  - title: Empty\n    items:\n")
    assert model.items == (Folder(title="Empty"),)


@pytest.mark.parametrize(
    ("source", "path", "message"),
    [
        ("items:\n  - {title: A, url: 'https://a', items: []}\n", "items[0]", "both url and items"),
        ("items:\n  - {title: A}\n", "items[0]", "expected url"),
        ("items:\n  - just text\n", "items[0]", "expected a bookmark"),
        ("items:\n  - 42\n", "items[0]", "expected a bookmark"),
        ("items:\n  - title: F\n    items: nope\n", "items[0].items", "must be a list"),
        (
            "items:\n  - title: F\n    items:\n      - {title: A, url: 'https://a', colour: red}\n",
            "items[0].items[0].colour",
            "Extra inputs",
        ),
        ("items:\n  - {title: A, url: no-scheme}\n", "items[0].url", "no scheme"),
        ("items:\n  - {url: 'https://a'}\n", "items[0].title", "Field required"),
        ("items: []\nextra: 1\n", "extra", "Extra inputs"),
    ],
)
def test_errors_point_at_the_authored_path(
    load: Load, source: str, path: str, message: str
) -> None:
    with pytest.raises(ValidationError) as caught:
        load(source)
    assert [issue.path for issue in caught.value.issues] == [path]
    assert message in caught.value.issues[0].message


def test_all_shape_errors_are_reported_together(load: Load) -> None:
    with pytest.raises(ValidationError) as caught:
        load("items:\n  - oops\n  - {title: x}\n")
    assert [issue.path for issue in caught.value.issues] == ["items[0]", "items[1]"]


def test_root_must_be_a_mapping(load: Load) -> None:
    with pytest.raises(ValidationError):
        load("- a\n- b\n")


def test_malformed_yaml_is_a_format_error(load: Load) -> None:
    with pytest.raises(FormatError):
        load("items: [unclosed\n")


def test_writer_uses_shorthand_only_when_lossless() -> None:
    text = YamlFormat().write(
        YamlFormat().read(
            "items:\n  - Plain: https://p.example\n"
            "  - {title: Tagged, url: 'https://t.example', tags: [x]}\n"
            "  - {title: url, url: 'https://keyword.example'}\n"
        )
    )
    assert "- Plain: https://p.example" in text
    assert "title: Tagged" in text
    assert "title: url" in text


def test_writer_can_drop_icons_and_dates(load: Load) -> None:
    model = load(
        "items:\n  - {title: A, url: 'https://a.example', icon: 'data:x', add_date: 2024-01-01}\n"
    )
    text = YamlFormat(icons=False, dates=False).write(model)
    assert "icon" not in text
    assert "add_date" not in text


@pytest.mark.parametrize(
    ("entry", "message"),
    [
        ("{title: A, url: 'https://a', attrs: {HREF: x}}", "cannot set HREF"),
        ("{title: A, url: 'https://a', attrs: {a: x, A: y}}", "differ only in case"),
        ("{title: A, url: 'https://a', tags: ['a,b']}", "commas"),
    ],
)
def test_model_rules_on_attrs_and_tags(load: Load, entry: str, message: str) -> None:
    with pytest.raises(ValidationError) as caught:
        load(f"items:\n  - {entry}\n")
    assert message in caught.value.issues[0].message


def test_attr_names_are_upper_cased(load: Load) -> None:
    bookmark = load("items:\n  - {title: A, url: 'https://a.example', attrs: {shortcut: s}}\n")
    assert bookmark.items[0] == Bookmark(
        title="A", url="https://a.example", attrs={"SHORTCUT": "s"}
    )


@pytest.mark.parametrize(
    ("entry", "expected"),
    [
        pytest.param(
            "{type: bookmark, title: A, url: 'https://a.example'}",
            Bookmark(title="A", url="https://a.example"),
            id="bookmark",
        ),
        pytest.param("{type: folder, title: A}", Folder(title="A"), id="folder without items"),
    ],
)
def test_entries_can_name_their_type(load: Load, entry: str, expected: Item) -> None:
    assert load(f"items:\n  - {entry}\n").items == (expected,)


def test_an_entry_with_too_little_says_what_is_expected(load: Load) -> None:
    with pytest.raises(ValidationError, match="expected url"):
        load("items:\n  - {title: A, tags: [b]}\n")
