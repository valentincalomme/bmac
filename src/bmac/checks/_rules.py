"""Collection-wide rules: URL schemes, duplicates, empty folders, the toolbar."""

from __future__ import annotations

from collections.abc import Callable, Collection, Iterator
from urllib.parse import urlsplit

from bmac._places import Place, Places
from bmac.checks._walk import Located, walk
from bmac.errors import Issue, Severity
from bmac.model import Bookmark, BookmarkFile, Folder

DEFAULT_SCHEMES = ("http", "https", "ftp", "file", "mailto", "about")
"""Schemes accepted without a rule. ``javascript`` is then accepted with a warning."""

Rule = Callable[[BookmarkFile, Collection[Located]], Iterator[Issue]]


def _schemes(root: BookmarkFile, located: Collection[Located]) -> Iterator[Issue]:
    listed = root.rules.schemes
    advice = (
        "to accept it, list it in rules.schemes with the others that you use"
        if listed is None
        else f"rules.schemes accepts {', '.join(listed)}"
    )
    for entry in located:
        if not isinstance(entry.item, Bookmark):
            continue
        scheme = urlsplit(entry.item.url).scheme.lower()
        if listed is None and scheme == "javascript":
            yield Issue(f"{entry.path}.url", "bookmarklet (javascript: URL)", Severity.WARNING)
        elif scheme not in (listed or DEFAULT_SCHEMES):
            yield Issue(f"{entry.path}.url", f"scheme {scheme!r} is not accepted; {advice}")


def _page(url: str) -> tuple[str, ...]:
    """The URL without differences that never matter: capitals in the host, and an empty path."""
    parts = urlsplit(url)
    if not parts.netloc:
        return (url,)
    # A user name and password come before the host, and there capitals do matter
    user, at, host = parts.netloc.rpartition("@")
    netloc = user + at + host.lower()
    return (parts.scheme, netloc, parts.path or "/", parts.query, parts.fragment)


def _near_duplicates(root: BookmarkFile, located: Collection[Located]) -> Iterator[Issue]:
    if root.rules.duplicates == "allow":
        return
    first_seen: dict[tuple[str, ...], tuple[Place, str]] = {}
    for entry in located:
        if not isinstance(entry.item, Bookmark):
            continue
        url = entry.item.url
        place, first = first_seen.setdefault(_page(url), (entry.place, url))
        if url != first:
            message = f"the same page as {place.seen_from(entry.place)}, written as {first}"
            yield Issue(f"{entry.path}.url", message, Severity.WARNING)


def _duplicates(root: BookmarkFile, located: Collection[Located]) -> Iterator[Issue]:
    if root.rules.duplicates == "allow":
        return
    severity = Severity(root.rules.duplicates)
    first_seen: dict[str, Place] = {}
    for entry in located:
        if not isinstance(entry.item, Bookmark):
            continue
        url = entry.item.url
        if url in first_seen:
            first = first_seen[url].seen_from(entry.place)
            yield Issue(f"{entry.path}.url", f"duplicate of {first}", severity)
        else:
            first_seen[url] = entry.place


def _blank_titles(_root: BookmarkFile, located: Collection[Located]) -> Iterator[Issue]:
    # Not an error, because browsers export bookmarks that are only an icon without a title
    for entry in located:
        if isinstance(entry.item, Bookmark | Folder) and not entry.item.title.strip():
            yield Issue(f"{entry.path}.title", "the title is blank", Severity.WARNING)


def _empty_folders(_root: BookmarkFile, located: Collection[Located]) -> Iterator[Issue]:
    for entry in located:
        if isinstance(entry.item, Folder) and not entry.item.items:
            yield Issue(entry.path, f"folder {entry.item.title!r} is empty")


def _toolbar(_root: BookmarkFile, located: Collection[Located]) -> Iterator[Issue]:
    toolbars = [e for e in located if isinstance(e.item, Folder) and e.item.toolbar]
    for entry in toolbars:
        if entry.depth > 0:
            yield Issue(entry.path, "only a top-level folder can be the toolbar")
    for entry in toolbars[1:]:
        first = toolbars[0].place.seen_from(entry.place)
        yield Issue(entry.path, f"only one folder can be the toolbar; {first} is")


RULES: tuple[Rule, ...] = (
    _schemes,
    _duplicates,
    _near_duplicates,
    _blank_titles,
    _empty_folders,
    _toolbar,
)


def check(root: BookmarkFile, places: Places | None = None) -> tuple[Issue, ...]:
    """Run every collection-wide rule and return the issues, in document order per rule.

    ``places`` says where each entry is written, which the model doesn't know. Without it,
    issues count the entries of the model, also if they came from several files.
    """
    located = tuple(walk(root.items, places or {}))
    return tuple(issue for rule in RULES for issue in rule(root, located))
