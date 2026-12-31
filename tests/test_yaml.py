"""YAML that PyYAML accepts, although it would lose something."""

from __future__ import annotations

import pytest

from bmac import FormatError, ValidationError, YamlFormat
from tests.conftest import Load


@pytest.mark.parametrize(
    ("text", "key", "line"),
    [
        pytest.param(
            "items:\n  - A: https://a.example\nitems:\n  - B: https://b.example\n",
            "items",
            3,
            id="at the top",
        ),
        pytest.param(
            "items:\n  - title: A\n    url: https://a.example\n    url: https://b.example\n",
            "url",
            4,
            id="in a bookmark",
        ),
    ],
)
def test_a_key_that_appears_twice_is_refused(text: str, key: str, line: int) -> None:
    """PyYAML keeps the last one, so bookmarks would disappear without a word."""
    with pytest.raises(FormatError, match=rf"(?s)key '{key}' appears twice.*line {line},"):
        YamlFormat().read(text)


def test_merge_keys_still_work(load: Load) -> None:
    """A mapping may repeat a key that it takes from another one, also through a second merge."""
    model = load(
        "items:\n"
        "  - &a {title: A, url: 'https://a.example', tags: [x]}\n"
        "  - &b {<<: *a, title: B, url: 'https://b.example'}\n"
        "  - {<<: *b, title: C, url: 'https://c.example'}\n"
    )
    assert [item.title for item in model.items if item.type == "bookmark"] == ["A", "B", "C"]


def test_a_key_that_is_a_list_is_reported_by_yaml(load: Load) -> None:
    with pytest.raises(FormatError, match="unhashable key"):
        load("? [a, b]\n: c\n")


def test_an_empty_file_is_reported_by_bmac_itself(load: Load) -> None:
    with pytest.raises(ValidationError, match="must be a mapping with an items list"):
        load("")
