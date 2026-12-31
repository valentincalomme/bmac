"""Collection-wide validation rules. Each rule has a test for its path and message."""

from __future__ import annotations

import pytest

from bmac import Severity, check
from tests.conftest import Load


def _issues(load: Load, source: str) -> list[tuple[str, Severity, str]]:
    return [(i.path, i.severity, i.message) for i in check(load(source))]


def test_valid_file_has_no_issues(load: Load) -> None:
    assert _issues(load, "items:\n  - A: https://a.example\n") == []


def test_unknown_scheme_is_an_error(load: Load) -> None:
    [(path, severity, message)] = _issues(load, "items:\n  - A: gopher://a.example\n")
    assert (path, severity) == ("items[0].url", Severity.ERROR)
    assert "gopher" in message


def test_allow_schemes_accepts_extra_schemes(load: Load) -> None:
    source = "allow_schemes: [Gopher]\nitems:\n  - A: gopher://a.example\n"
    assert _issues(load, source) == []


def test_bookmarklets_are_a_warning(load: Load) -> None:
    [(path, severity, _)] = _issues(load, "items:\n  - A: 'javascript:alert(1)'\n")
    assert (path, severity) == ("items[0].url", Severity.WARNING)


def test_duplicate_urls_name_the_first_occurrence(load: Load) -> None:
    source = (
        "items:\n  - A: https://a.example\n  - title: F\n    items:\n      - B: https://a.example\n"
    )
    [(path, severity, message)] = _issues(load, source)
    assert (path, severity) == ("items[1].items[0].url", Severity.ERROR)
    assert message == "duplicate of items[0]"


def test_allow_duplicates_turns_them_into_warnings(load: Load) -> None:
    source = "allow_duplicates: true\nitems:\n  - A: https://a.example\n  - B: https://a.example\n"
    [(_, severity, _)] = _issues(load, source)
    assert severity is Severity.WARNING


def test_empty_folders_are_errors(load: Load) -> None:
    [(path, severity, _)] = _issues(load, "items:\n  - title: Empty\n    items: []\n")
    assert (path, severity) == ("items[0]", Severity.ERROR)


def test_only_one_toolbar(load: Load) -> None:
    source = (
        "items:\n"
        "  - {title: T1, toolbar: true, items: [{A: 'https://a.example'}]}\n"
        "  - {title: T2, toolbar: true, items: [{B: 'https://b.example'}]}\n"
    )
    [(path, _, message)] = _issues(load, source)
    assert path == "items[1]"
    assert "items[0]" in message


def test_toolbar_must_be_top_level(load: Load) -> None:
    source = (
        "items:\n  - title: Outer\n    items:\n"
        "      - {title: T, toolbar: true, items: [{A: 'https://a.example'}]}\n"
    )
    [(path, _, message)] = _issues(load, source)
    assert path == "items[0].items[0]"
    assert "top-level" in message


def test_blank_titles_are_a_warning(load: Load) -> None:
    """They are hard to find in a browser, but exports can have bookmarks that are only an icon."""
    source = "items:\n  - title: ' '\n    items:\n      - {title: '', url: 'https://a.example'}\n"
    assert _issues(load, source) == [
        ("items[0].title", Severity.WARNING, "the title is blank"),
        ("items[0].items[0].title", Severity.WARNING, "the title is blank"),
    ]


def test_the_same_page_written_differently_is_a_warning(load: Load) -> None:
    source = (
        "items:\n  - A: https://example.com\n  - B: https://example.com/\n"
        "  - C: HTTPS://EXAMPLE.com\n"
    )
    message = "the same page as items[0], written as https://example.com"
    assert _issues(load, source) == [
        ("items[1].url", Severity.WARNING, message),
        ("items[2].url", Severity.WARNING, message),
    ]


@pytest.mark.parametrize(
    ("first", "second"),
    [
        pytest.param("https://a.example/docs", "https://a.example/docs/", id="a slash at the end"),
        pytest.param("https://a.example/Docs", "https://a.example/docs", id="capitals in the path"),
        pytest.param("https://a.example/?q=A", "https://a.example/?q=a", id="another query"),
        pytest.param("https://a.example/#a", "https://a.example/#b", id="another heading"),
        pytest.param("http://a.example", "https://a.example", id="another scheme"),
        pytest.param("https://Me@a.example", "https://me@a.example", id="another user"),
        pytest.param("mailto:A@a.example", "mailto:a@a.example", id="without a host"),
    ],
)
def test_urls_that_can_be_different_pages_are_fine(load: Load, first: str, second: str) -> None:
    assert _issues(load, f"items:\n  - A: '{first}'\n  - B: '{second}'\n") == []
