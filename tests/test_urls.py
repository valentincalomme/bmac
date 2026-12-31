"""The one way to write a URL that bmac compares: what a browser makes of it, and no more."""

from __future__ import annotations

import pytest
from hypothesis import example, given
from hypothesis import strategies as st

from bmac._urls import comparable_url, normalize_url


@pytest.mark.parametrize(
    ("url", "normal"),
    [
        pytest.param("HTTPS://A.Example/Docs", "https://a.example/Docs", id="capitals"),
        pytest.param("https://a.example", "https://a.example/", id="no path"),
        pytest.param("https://a.example?q=1", "https://a.example/?q=1", id="no path but a query"),
        pytest.param("http://a.example:80/", "http://a.example/", id="usual port of http"),
        pytest.param("https://a.example:443/", "https://a.example/", id="usual port of https"),
        pytest.param("https://a.example:/", "https://a.example/", id="colon without a port"),
        pytest.param("http://a.example:0443/", "http://a.example:443/", id="zero before a port"),
        pytest.param("https://[::1]:443/", "https://[::1]/", id="IPv6 address"),
        pytest.param("https://a.example/x/../y", "https://a.example/y", id="up one folder"),
        pytest.param("https://a.example/../y", "https://a.example/y", id="up from the top"),
        pytest.param("https://a.example/x/%2E%2e/y", "https://a.example/y", id="escaped dots"),
        pytest.param("https://a.example/x/./", "https://a.example/x/", id="the same folder"),
        pytest.param("https://a.example/x/y/..", "https://a.example/x/", id="ends in a folder"),
        pytest.param("https://a.example\\x", "https://a.example/x", id="backslash"),
    ],
)
def test_differences_that_a_browser_removes_are_removed(url: str, normal: str) -> None:
    """Each result is what ``new URL(url).href`` gives in JavaScript."""
    assert normalize_url(url) == normal


@pytest.mark.parametrize(
    "url",
    [
        pytest.param("https://www.a.example/docs/?b=2&a=1#Top", id="www, slash, query, heading"),
        pytest.param("https://a.example/?next=/x/../y", id="dots in a query"),
        pytest.param("https://a.example/a%2fb//c", id="escaped and double slashes"),
        pytest.param("https://a.example/?", id="empty query"),
        pytest.param("https://Me:Secret@a.example/", id="user name and password"),
        pytest.param("https://a.example:8443/", id="another port"),
        pytest.param("mailto:Me@A.example", id="no host"),
        pytest.param("obsidian://Vault/Note", id="a scheme of an app, where capitals can matter"),
        pytest.param("https://a:b:443/", id="not a valid host"),
    ],
)
def test_everything_else_stays_because_it_can_be_another_page(url: str) -> None:
    assert normalize_url(url) == url


@given(
    st.builds(
        "{}://{}{}".format,
        st.sampled_from(["http", "HTTPS", "ftp", "file"]),
        st.text("aB.:@[]4380", max_size=8),
        st.text("/\\.%2eEa?#", max_size=12),
    )
)
@example("https://a.example/x//../..")
def test_doing_it_twice_changes_nothing(url: str) -> None:
    once = normalize_url(url)
    assert normalize_url(once) == once


PAGE = "https://a.example/docs"
DIFFERENCES = [
    pytest.param("http", "http://a.example/docs", id="http"),
    pytest.param("www", "https://www.a.example/docs", id="www"),
    pytest.param("trailing_slash", "https://a.example/docs/", id="slash at the end"),
    pytest.param("fragment", "https://a.example/docs#top", id="fragment"),
    pytest.param("tracking", "https://a.example/docs?UTM_source=x&gclid=1&fbclid", id="tracking"),
]
ALL = ("http", "www", "trailing_slash", "fragment", "tracking")


@pytest.mark.parametrize(("name", "url"), DIFFERENCES)
def test_a_difference_is_ignored_only_when_it_is_named(name: str, url: str) -> None:
    others = [other for other in ALL if other != name]
    assert comparable_url(url, [name]) == comparable_url(PAGE, [name])
    assert comparable_url(url, others) != comparable_url(PAGE, others)


def test_all_differences_can_be_ignored_together() -> None:
    url = "http://www.a.example:80/docs/?utm_source=x#top"
    assert comparable_url(url, ALL) == comparable_url(PAGE, ALL)


@pytest.mark.parametrize(
    "url",
    [
        pytest.param("https://a.example/docs?q=1&utm_source=x", id="the rest of a query"),
        pytest.param("https://a.example/docs?my_utm_source=x", id="a name that contains utm_"),
        pytest.param("https://wwwa.example/docs", id="a host that starts with www"),
        pytest.param("https://docs.a.example/docs", id="another subdomain"),
        pytest.param("https://a.example/Docs", id="capitals in the path"),
        pytest.param("https://a.example:8443/docs", id="another port"),
        pytest.param("ftp://a.example/docs", id="another scheme"),
        pytest.param("mailto:docs@a.example", id="no host"),
    ],
)
def test_other_differences_count_even_when_everything_is_ignored(url: str) -> None:
    assert comparable_url(url, ALL) != comparable_url(PAGE, ALL)
