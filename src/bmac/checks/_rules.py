"""Collection-wide rules: URL schemes, duplicates, empty folders, the toolbar."""

from __future__ import annotations

from collections.abc import Callable, Collection, Iterable, Iterator, MutableSequence
from urllib.parse import urlsplit

from bmac._places import Place, Places
from bmac._urls import UrlPattern, address, comparable_url
from bmac.checks._walk import Located, walk
from bmac.errors import Issue, Severity
from bmac.model import Bookmark, BookmarkFile, Folder

DEFAULT_SCHEMES = ("http", "https", "ftp", "file", "mailto", "about")
"""Schemes accepted without a rule. ``javascript`` is then accepted with a warning."""

Rule = Callable[[BookmarkFile, Collection[Located]], Iterator[Issue]]


def _schemes(root: BookmarkFile, located: Collection[Located]) -> Iterator[Issue]:
    listed = root.rules.schemes
    advice = (
        "to accept it, list it with the others that you use in rules.schemes of the file you build"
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


def _patterns(texts: Iterable[str], where: str, issues: MutableSequence[Issue]) -> list[UrlPattern]:
    patterns: list[UrlPattern] = []
    for index, text in enumerate(texts):
        try:
            patterns.append(UrlPattern(text))
        except ValueError as exc:
            issues.append(Issue(f"{where}[{index}]", str(exc)))
    return patterns


def _url_lists(root: BookmarkFile, located: Collection[Located]) -> Iterator[Issue]:
    unreadable: list[Issue] = []
    allowed = _patterns(root.rules.allow_urls, "rules.allow_urls", unreadable)
    blocked = _patterns(root.rules.block_urls, "rules.block_urls", unreadable)
    if unreadable:
        yield from unreadable
        return
    for entry in located:
        target = address(entry.item.url) if isinstance(entry.item, Bookmark) else None
        if target is None:
            continue
        for text, pattern in zip(root.rules.block_urls, blocked, strict=True):
            if pattern.matches(target):
                yield Issue(f"{entry.path}.url", f"blocked by {text!r} in rules.block_urls")
                break
        else:
            if allowed and not any(pattern.matches(target) for pattern in allowed):
                yield Issue(f"{entry.path}.url", "matches no pattern in rules.allow_urls")


def _duplicates(root: BookmarkFile, located: Collection[Located]) -> Iterator[Issue]:
    if root.rules.duplicates == "allow":
        return
    severity = Severity(root.rules.duplicates)
    first_seen: dict[str, tuple[Place, str]] = {}
    for entry in located:
        if not isinstance(entry.item, Bookmark):
            continue
        url = entry.item.url
        page = comparable_url(url, root.rules.duplicates_ignore)
        if page not in first_seen:
            first_seen[page] = (entry.place, url)
            continue
        place, first = first_seen[page]
        where = place.seen_from(entry.place)
        spelling = "" if url == first else f", written as {first}"
        yield Issue(f"{entry.path}.url", f"duplicate of {where}{spelling}", severity)


def _required(root: BookmarkFile, located: Collection[Located]) -> Iterator[Issue]:
    for entry in located:
        if not isinstance(entry.item, Bookmark):
            continue
        for key in root.rules.require:
            if not getattr(entry.item, key):
                # The short form has no room for it, so say where it goes
                message = f"no {key}, which rules.require asks for next to title and url"
                yield Issue(entry.path, message)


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
    _url_lists,
    _duplicates,
    _required,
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
