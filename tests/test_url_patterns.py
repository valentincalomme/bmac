"""Which URLs a pattern in ``allow_urls`` or ``block_urls`` matches."""

from __future__ import annotations

import pytest

from bmac._urls import UrlPattern, address


def _matches(pattern: str, url: str) -> bool:
    target = address(url)
    assert target is not None, f"{url} has no host to compare"
    return UrlPattern(pattern).matches(target)


@pytest.mark.parametrize(
    ("pattern", "url"),
    [
        pytest.param("a.example", "https://a.example", id="the host"),
        pytest.param("a.example", "http://docs.a.example/x?q=1#top", id="a page of a subdomain"),
        pytest.param("A.example", "https://a.EXAMPLE./", id="capitals and a dot at the end"),
        pytest.param("a.example", "https://b.example@a.example/", id="after a user name"),
        pytest.param("*.a.example", "https://docs.a.example/", id="only subdomains"),
        pytest.param("a.example/docs", "https://a.example/docs", id="the page"),
        pytest.param("a.example/docs/", "https://a.example/docs/x/y", id="below the page"),
        pytest.param("a.example/docs", "https://a.example/x/../docs", id="dots in the path"),
        pytest.param("a.example/*/issues", "https://a.example/me/it/issues/1", id="any text"),
        pytest.param("HTTP://a.example", "http://a.example/", id="the scheme"),
        pytest.param("*://a.example", "ftp://a.example/", id="any scheme"),
        pytest.param("obsidian://vault", "obsidian://Vault/note", id="the scheme of an app"),
        pytest.param("a.example:443", "https://a.example/", id="the usual port"),
        pytest.param("[::1]:8080", "http://[::1]:8080/", id="an IPv6 address and a port"),
        pytest.param("*?*token=*", "https://a.example/x?a=1&token=2#top", id="part of a query"),
        pytest.param("a.example?q=1", "https://a.example/x?q=1", id="the whole query"),
    ],
)
def test_a_pattern_matches_what_it_names_and_everything_below(pattern: str, url: str) -> None:
    assert _matches(pattern, url), f"{pattern} should match {url}"


@pytest.mark.parametrize(
    ("pattern", "url"),
    [
        pytest.param("a.example", "https://nota.example/", id="a longer name"),
        pytest.param("a.example", "https://a.example.other.test/", id="the name in front"),
        pytest.param("a.example", "https://other.test/a.example?a.example", id="after the host"),
        pytest.param("a.example", "https://a.example@other.test/", id="as a user name"),
        pytest.param("a.example", "https://other.test\\\\.a.example/", id="after a backslash"),
        pytest.param("a.example", "https://aXexample/", id="a dot is only a dot"),
        pytest.param("a.example", "https:/a.example/", id="a URL without a readable host"),
        pytest.param("a.example", "https://a.example:x/", id="a port that is not a number"),
        pytest.param("*.a.example", "https://a.example/", id="the host above the subdomains"),
        pytest.param("a.example/docs", "https://a.example/docs-old", id="a longer page name"),
        pytest.param("a.example/docs", "https://a.example/Docs", id="other capitals in the path"),
        pytest.param("a.example/docs", "https://a.example/docs/../x", id="out of the folder"),
        pytest.param("http://a.example", "https://a.example/", id="another scheme"),
        pytest.param("a.example:80", "https://a.example/", id="another port"),
        pytest.param("*?*token=*", "https://a.example/token=1#?token=1", id="not in the query"),
    ],
)
def test_a_pattern_does_not_match_what_only_looks_like_it(pattern: str, url: str) -> None:
    """A URL that slips through here would make a list of allowed sites useless."""
    assert not _matches(pattern, url), f"{pattern} should not match {url}"


@pytest.mark.parametrize("url", ["mailto:me@a.example", "about:blank", "file:///home/me/x.html"])
def test_a_url_without_a_host_is_not_compared(url: str) -> None:
    assert address(url) is None


@pytest.mark.parametrize("text", ["", "https://", "/docs", "?q=1", "a b.example", "a.example:x"])
def test_a_pattern_needs_a_host(text: str) -> None:
    with pytest.raises(ValueError, match="write a host"):
        UrlPattern(text)
