"""One way to write each URL, to find bookmarks that open the same page."""

from __future__ import annotations

import re

_DEFAULT_PORTS = {"http": 80, "https": 443, "ftp": 21}
"""The schemes that a browser rewrites, with the port that each has when none is written."""

_URL = re.compile(r"([A-Za-z]+)://([^/?#\\]+)([^?#]*)(.*)", re.DOTALL)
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
