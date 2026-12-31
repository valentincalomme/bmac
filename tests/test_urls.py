"""The one way to write a URL that bmac compares: what a browser makes of it, and no more."""

from __future__ import annotations

import pytest
from hypothesis import example, given
from hypothesis import strategies as st

from bmac._urls import normalize_url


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
