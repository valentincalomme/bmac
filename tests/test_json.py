"""JSON holds the same bookmarks as YAML."""

from __future__ import annotations

import pytest

from bmac import FormatError, JsonFormat
from tests.conftest import Load


def test_dates_are_written_as_text_and_read_back(load: Load) -> None:
    model = load("items:\n  - {title: A, url: 'https://a.example', add_date: 2024-01-02}\n")
    text = JsonFormat().write(model)
    assert '"add_date": "2024-01-02T00:00:00+00:00"' in text
    assert JsonFormat().read(text) == model


def test_malformed_json_says_where_it_breaks() -> None:
    with pytest.raises(FormatError, match=r"invalid JSON: .* line 1 column 2"):
        JsonFormat().read("{")


def test_a_key_that_appears_twice_is_refused() -> None:
    """Python keeps the last one, so bookmarks would disappear without a word."""
    text = '{"items": [{"A": "https://a.example"}], "items": []}'
    with pytest.raises(FormatError, match="key 'items' appears twice"):
        JsonFormat().read(text)
