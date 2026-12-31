"""One way to write each URL, and patterns that describe some of them."""

from __future__ import annotations

import re
from collections.abc import Container
from typing import NamedTuple

_DEFAULT_PORTS = {"http": 80, "https": 443, "ftp": 21}
"""The schemes that a browser rewrites, with the port that each has when none is written."""

_URL = re.compile(r"([A-Za-z][A-Za-z0-9+.-]*)://([^/?#\\]+)([^?#]*)(.*)", re.DOTALL)
_AUTHORITY = re.compile(r"(.*@)?([^@:\[\]]+|\[[^@\[\]]+\])(?::([0-9]*))?", re.DOTALL)


def _without_dots(path: str) -> str:
    """Resolve ``.`` and ``..`` in an absolute path, also when they are written as ``%2e``."""
    kept: list[str] = []
    segments = path.split("/")[1:]
    for index, segment in enumerate(segments):
        plain = segment.lower().replace("%2e", ".")
        if plain == ".." and kept:
            kept.pop()
        if plain not in {".", ".."}:
            kept.append(segment)
        elif index == len(segments) - 1:
            kept.append("")
    return "/" + "/".join(kept)


def normalize_url(url: str) -> str:
    """Write a URL the way a browser does when it opens it, so that it can't open another page.

    A site may answer differently to anything else, such as ``www.``, a slash at the end of a
    path or the order of a query, so all of that stays.
    """
    found = _URL.fullmatch(url)
    if not found:
        return url
    scheme, authority, path, rest = found.groups()
    scheme = scheme.lower()
    parts = _AUTHORITY.fullmatch(authority)
    if scheme not in _DEFAULT_PORTS or not parts:
        return url
    # Capitals do matter in a user name and password
    user, host, port = parts.groups(default="")
    if port and int(port) != _DEFAULT_PORTS[scheme]:
        host += f":{int(port)}"
    path = _without_dots(path.replace("\\", "/") or "/")
    return f"{scheme}://{user}{host.lower()}{path}{rest}"


_PAGE = re.compile(r"https?://(.*@)?([^/@]+)(/[^?#]*)(?:\?([^#]*))?(#.*)?", re.DOTALL)
_TRACKING = re.compile(r"(utm_[^=]*|gclid|fbclid)(=.*)?", re.DOTALL | re.IGNORECASE)


def comparable_url(url: str, ignore: Container[str]) -> str:
    """The normal form without the differences to ignore. Only for comparing, never to open.

    These often lead to the same page, but not always, so nothing is ignored unless asked.
    """
    normal = normalize_url(url)
    found = _PAGE.fullmatch(normal)
    if not found:
        return normal
    user, host, path, query, fragment = found.groups(default="")
    scheme = "https" if "http" in ignore else normal.partition(":")[0]
    if "www" in ignore:
        host = host.removeprefix("www.")
    if "trailing_slash" in ignore:
        path = path.removesuffix("/")
    if "tracking" in ignore:
        query = "&".join(part for part in query.split("&") if not _TRACKING.fullmatch(part))
    if "fragment" in ignore:
        fragment = ""
    return f"{scheme}://{user}{host}{path}?{query}{fragment}"


class Address(NamedTuple):
    """The parts of a URL that a pattern looks at."""

    scheme: str
    host: str
    port: int | None
    path: str
    query: str


def address(url: str) -> Address | None:
    """Split a URL, or give ``None`` if its kind has no host, such as ``mailto:``."""
    found = _URL.fullmatch(normalize_url(url))
    if not found:
        scheme = url.partition(":")[0].lower()
        # A browser finds a host in https:/a.example too. Nothing matches an empty host, so an
        # allow list refuses this instead of leaving it unchecked.
        return Address(scheme, "", None, "", "") if scheme in _DEFAULT_PORTS else None
    scheme, authority, path, rest = found.groups()
    scheme = scheme.lower()
    parts = _AUTHORITY.fullmatch(authority)
    _, host, port = parts.groups(default="") if parts else ("", "", "")
    return Address(
        scheme,
        # The dot at the end of a full domain name doesn't lead to another site
        host.lower().rstrip("."),
        int(port) if port else _DEFAULT_PORTS.get(scheme),
        path,
        rest.partition("#")[0].removeprefix("?"),
    )


_PATTERN = re.compile(
    r"(?:(\*|[A-Za-z][A-Za-z0-9+.-]*)://)?"  # scheme
    r"([^\s/?#@:\[\]]+|\[[^\s/?#@\[\]]+\])"  # host
    r"(?::([0-9]+))?"  # port
    r"(/[^\s?#]*)?"  # path
    r"(?:\?([^\s#]*))?"  # query
)


def _glob(text: str) -> str:
    """The regular expression for text in which ``*`` stands for any text, and nothing else is."""
    return ".*".join(re.escape(part) for part in text.split("*"))


class UrlPattern:
    """A pattern such as ``example.org/docs``, which matches a host and everything below it."""

    def __init__(self, text: str) -> None:
        """Read the pattern, or raise ``ValueError`` if it isn't one."""
        found = _PATTERN.fullmatch(text)
        if not found:
            msg = f"can't read {text!r}; write a host, such as example.org or example.org/docs"
            raise ValueError(msg)
        scheme, host, port, path, query = found.groups()
        self._scheme = None if scheme == "*" else scheme and scheme.lower()
        # Each part is compared by itself, so a host in the query of another site never matches
        self._host = re.compile(rf"(?:.*\.)?{_glob(host.lower())}", re.DOTALL)
        self._port = port and int(port)
        # Only whole names, so /docs doesn't match /docs-old
        self._path = re.compile(rf"{_glob((path or '').rstrip('/'))}(?:/.*)?", re.DOTALL)
        self._query = re.compile(".*" if query is None else _glob(query), re.DOTALL)

    def matches(self, target: Address) -> bool:
        """Whether every part that the pattern names fits."""
        return (
            self._scheme in {None, target.scheme}
            and self._port in {None, target.port}
            and self._host.fullmatch(target.host) is not None
            and self._path.fullmatch(target.path) is not None
            and self._query.fullmatch(target.query) is not None
        )
