"""Collection-wide validation rules. Each rule has a test for its path and message."""

from __future__ import annotations

import pytest

from bmac import Severity, ValidationError, check
from tests.conftest import Load


def _issues(load: Load, source: str) -> list[tuple[str, Severity, str]]:
    return [(i.path, i.severity, i.message) for i in check(load(source))]


def test_valid_file_has_no_issues(load: Load) -> None:
    assert _issues(load, "items:\n  - A: https://a.example\n") == []


def test_unknown_scheme_is_an_error(load: Load) -> None:
    [(path, severity, message)] = _issues(load, "items:\n  - A: gopher://a.example\n")
    assert (path, severity) == ("items[0].url", Severity.ERROR)
    assert "gopher" in message


def test_a_listed_scheme_is_accepted(load: Load) -> None:
    source = "rules: {schemes: [Gopher]}\nitems:\n  - A: gopher://a.example\n"
    assert _issues(load, source) == []


def test_a_list_of_schemes_replaces_the_usual_ones(load: Load) -> None:
    """Otherwise a file could never ask for https only."""
    source = (
        "rules: {schemes: [https]}\nitems:\n  - A: https://a.example\n  - B: http://b.example\n"
    )
    assert _issues(load, source) == [
        (
            "items[1].url",
            Severity.ERROR,
            "scheme 'http' is not accepted; rules.schemes accepts https",
        )
    ]


def test_bookmarklets_are_a_warning(load: Load) -> None:
    [(path, severity, _)] = _issues(load, "items:\n  - A: 'javascript:alert(1)'\n")
    assert (path, severity) == ("items[0].url", Severity.WARNING)


@pytest.mark.parametrize(
    ("schemes", "severities"),
    [
        pytest.param("[javascript]", [], id="listed, so meant to be there"),
        pytest.param("[https]", [Severity.ERROR], id="not listed"),
    ],
)
def test_a_list_of_schemes_decides_about_bookmarklets_too(
    load: Load, schemes: str, severities: list[Severity]
) -> None:
    source = f"rules: {{schemes: {schemes}}}\nitems:\n  - A: 'javascript:alert(1)'\n"
    assert [severity for _, severity, _ in _issues(load, source)] == severities


@pytest.mark.parametrize(
    ("schemes", "message"),
    [
        pytest.param("[]", "at least one scheme", id="none, which would refuse every URL"),
        pytest.param("['https://']", "only the part before the colon", id="more than the name"),
    ],
)
def test_a_list_of_schemes_that_cannot_work_is_refused(
    load: Load, schemes: str, message: str
) -> None:
    with pytest.raises(ValidationError) as caught:
        load(f"rules: {{schemes: {schemes}}}\nitems: []\n")
    [issue] = caught.value.issues
    assert issue.path == "rules.schemes"
    assert message in issue.message


@pytest.mark.parametrize("layout", ["items", "bookmarks"])
def test_the_settings_of_the_first_release_candidate_name_their_replacement(
    load: Load, layout: str
) -> None:
    with pytest.raises(ValidationError) as caught:
        load(f"allow_schemes: [gopher]\nallow_duplicates: true\n{layout}: []\n")
    assert [(issue.path, issue.message) for issue in caught.value.issues] == [
        ("allow_duplicates", "no longer a setting; write duplicates: warning under rules"),
        (
            "allow_schemes",
            "no longer a setting; list every scheme that you use in schemes, under rules",
        ),
    ]


def test_duplicate_urls_name_the_first_occurrence(load: Load) -> None:
    source = (
        "items:\n  - A: https://a.example\n  - title: F\n    items:\n      - B: https://a.example\n"
    )
    [(path, severity, message)] = _issues(load, source)
    assert (path, severity) == ("items[1].items[0].url", Severity.ERROR)
    assert message == "duplicate of items[0]"


@pytest.mark.parametrize(
    ("level", "severities"),
    [("error", [Severity.ERROR]), ("warning", [Severity.WARNING]), ("allow", [])],
)
@pytest.mark.parametrize("layout", ["items", "bookmarks"])
def test_a_file_decides_how_serious_duplicates_are(
    load: Load, layout: str, level: str, severities: list[Severity]
) -> None:
    source = (
        f"rules: {{duplicates: {level}}}\n"
        f"{layout}:\n  - A: https://a.example\n  - B: https://a.example\n"
    )
    assert [severity for _, severity, _ in _issues(load, source)] == severities


def test_allowed_duplicates_can_be_written_differently_too(load: Load) -> None:
    source = (
        "rules: {duplicates: allow}\n"
        "items:\n  - A: https://example.com\n  - B: https://example.com/\n"
    )
    assert _issues(load, source) == []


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


def test_a_duplicate_written_differently_shows_the_first_spelling(load: Load) -> None:
    """Without it, the two URLs in the file don't look like duplicates."""
    source = (
        "items:\n  - A: https://example.com\n  - B: https://example.com/\n"
        "  - C: https://example.com/\n"
    )
    message = "duplicate of items[0], written as https://example.com"
    assert _issues(load, source) == [
        ("items[1].url", Severity.ERROR, message),
        ("items[2].url", Severity.ERROR, message),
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


def test_a_blocked_url_names_the_pattern_even_if_another_list_allows_it(load: Load) -> None:
    source = (
        "rules: {allow_urls: [a.example], block_urls: [b.example, old.a.example]}\n"
        "items:\n  - A: https://a.example\n  - B: https://old.a.example\n"
    )
    assert _issues(load, source) == [
        ("items[1].url", Severity.ERROR, "blocked by 'old.a.example' in rules.block_urls")
    ]


def test_with_an_allow_list_every_url_has_to_match(load: Load) -> None:
    source = (
        "rules: {allow_urls: [a.example, b.example]}\n"
        "items:\n  - B: https://b.example\n  - C: https://c.example\n"
        "  - Not a host, but a browser opens it: https:/c.example/x\n"
        "  - No host at all: mailto:me@c.example\n"
    )
    message = "matches no pattern in rules.allow_urls"
    assert _issues(load, source) == [
        ("items[1].url", Severity.ERROR, message),
        ("items[2].url", Severity.ERROR, message),
    ]


def test_an_unreadable_pattern_is_reported_at_its_own_place(load: Load) -> None:
    """Only that, because without the pattern bmac can't say which URLs are fine."""
    source = (
        "rules: {allow_urls: [a.example], block_urls: [b.example, 'https://']}\n"
        "items:\n  - C: https://c.example\n"
    )
    [(path, severity, message)] = _issues(load, source)
    assert (path, severity) == ("rules.block_urls[1]", Severity.ERROR)
    assert "'https://'" in message


def test_a_missing_description_is_reported_at_the_bookmark(load: Load) -> None:
    """A blank one says as little as none. Folders need no description."""
    source = (
        "rules: {require: [description]}\n"
        "items:\n  - A: https://a.example\n  - title: Folder\n    items:\n"
        "      - {title: B, url: 'https://b.example', description: ' '}\n"
        "      - {title: C, url: 'https://c.example', description: What it is for}\n"
    )
    message = "no description, which rules.require asks for next to title and url"
    assert _issues(load, source) == [
        ("items[0]", Severity.ERROR, message),
        ("items[1].items[0]", Severity.ERROR, message),
    ]


def test_each_missing_key_has_its_own_message(load: Load) -> None:
    source = "rules: {require: [description, tags]}\nitems:\n  - A: https://a.example\n"
    assert [message.split(",")[0] for _, _, message in _issues(load, source)] == [
        "no description",
        "no tags",
    ]


def test_only_keys_that_people_write_can_be_required(load: Load) -> None:
    with pytest.raises(ValidationError) as caught:
        load("rules: {require: [icon]}\nitems: []\n")
    [issue] = caught.value.issues
    assert issue.path == "rules.require[0]"
    assert "'description' or 'tags'" in issue.message


def test_a_file_decides_which_differences_between_urls_count(load: Load) -> None:
    items = "items:\n  - A: http://a.example/x\n  - B: https://a.example/x\n"
    assert _issues(load, items) == []
    assert _issues(load, "rules: {duplicates_ignore: [http]}\n" + items) == [
        ("items[1].url", Severity.ERROR, "duplicate of items[0], written as http://a.example/x")
    ]
