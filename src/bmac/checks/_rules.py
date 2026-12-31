"""Collection-wide rules: URL schemes, duplicates, empty folders, the toolbar."""

from __future__ import annotations

from collections.abc import Callable, Collection, Iterator
from collections.abc import Set as AbstractSet
from urllib.parse import urlsplit

from bmac._places import Places
from bmac._urls import UrlPattern, address, comparable_url
from bmac.checks._walk import Located, Policy, walk
from bmac.errors import Issue, Severity
from bmac.model import Bookmark, BookmarkFile, Folder

DEFAULT_SCHEMES = ("http", "https", "ftp", "file", "mailto", "about")
"""Schemes accepted without a rule. ``javascript`` is then accepted with a warning."""

Rule = Callable[[BookmarkFile, Collection[Located]], Iterator[Issue]]


def _schemes(_root: BookmarkFile, located: Collection[Located]) -> Iterator[Issue]:
    for entry in located:
        if not isinstance(entry.item, Bookmark):
            continue
        listed = entry.rules.schemes
        scheme = urlsplit(entry.item.url).scheme.lower()
        if listed is None and scheme == "javascript":
            yield Issue(f"{entry.path}.url", "bookmarklet (javascript: URL)", Severity.WARNING)
        elif scheme not in (listed or DEFAULT_SCHEMES):
            advice = (
                "to accept it, list it with the others that you use in rules.schemes of the file "
                "you build"
                if listed is None
                else f"{entry.rule_name('schemes')} accepts {', '.join(listed)}"
            )
            yield Issue(f"{entry.path}.url", f"scheme {scheme!r} is not accepted; {advice}")


def _url_lists(root: BookmarkFile, located: Collection[Located]) -> Iterator[Issue]:
    written = [("rules", root.rules)]
    written += [(f"{e.path}.rules", e.item.rules) for e in located if isinstance(e.item, Folder)]
    patterns: dict[str, UrlPattern] = {}
    readable = True
    for where, rules in written:
        for key, texts in (("allow_urls", rules.allow_urls), ("block_urls", rules.block_urls)):
            for index, text in enumerate(texts):
                try:
                    patterns[text] = UrlPattern(text)
                except ValueError as exc:
                    readable = False
                    yield Issue(f"{where}.{key}[{index}]", str(exc))
    if not readable:
        return
    for entry in located:
        target = address(entry.item.url) if isinstance(entry.item, Bookmark) else None
        if target is None:
            continue
        allowed, blocked = entry.rules.allow_urls, entry.rules.block_urls
        found = next((text for text in blocked if patterns[text].matches(target)), None)
        if found is not None:
            message = f"blocked by {found!r} in {entry.rule_name('block_urls')}"
            yield Issue(f"{entry.path}.url", message)
        elif allowed and not any(patterns[text].matches(target) for text in allowed):
            message = f"matches no pattern in {entry.rule_name('allow_urls')}"
            yield Issue(f"{entry.path}.url", message)


_LEVELS = ("error", "warning", "allow")
"""What ``duplicates`` can be, from strict to relaxed."""


_Strictness = tuple[str, AbstractSet[str]]


def _strictness(entry: Located) -> _Strictness:
    """How strict a bookmark is about duplicates, and which differences it ignores."""
    return entry.rules.duplicates, frozenset(entry.rules.duplicates_ignore)


def _duplicates(_root: BookmarkFile, located: Collection[Located]) -> Iterator[Issue]:
    """Compare each bookmark with the earlier ones, by the more relaxed of their two rules.

    So a folder that may repeat URLs can do so wherever the other bookmark is, and a strict
    folder is only about what is in it.
    """
    bookmarks = [(entry, entry.item.url) for entry in located if isinstance(entry.item, Bookmark)]
    others = {_strictness(entry) for entry, _ in bookmarks}
    # Looking a page up by the rules of the other bookmark keeps this fast for large files
    first_seen: dict[tuple[_Strictness, AbstractSet[str], str], int] = {}
    for index, (entry, url) in enumerate(bookmarks):
        own = _strictness(entry)
        found: dict[str, int] = {}
        pages: list[tuple[_Strictness, AbstractSet[str], str]] = []
        for other in others:
            shared = own[1] & other[1]
            page = comparable_url(url, shared)
            earlier = first_seen.get((other, shared, page))
            if earlier is not None:
                level = max(own[0], other[0], key=_LEVELS.index)
                found[level] = min(earlier, found.get(level, earlier))
            pages.append((own, shared, page))
        # Only now, or the bookmark would find itself
        for key in pages:
            first_seen.setdefault(key, index)
        # One message for each bookmark, about the strictest of its duplicates
        severity = next((severity for severity in Severity if severity in found), None)
        if severity is not None:
            first, first_url = bookmarks[found[severity]]
            where = first.place.seen_from(entry.place)
            spelling = "" if first_url == url else f", written as {first_url}"
            yield Issue(f"{entry.path}.url", f"duplicate of {where}{spelling}", severity)


def _required(_root: BookmarkFile, located: Collection[Located]) -> Iterator[Issue]:
    for entry in located:
        if not isinstance(entry.item, Bookmark):
            continue
        for key in entry.rules.require:
            if not getattr(entry.item, key):
                # The short form has no room for it, so say where it goes
                asks = entry.rule_name("require")
                yield Issue(entry.path, f"no {key}, which {asks} asks for next to title and url")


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
    located = tuple(walk(root.items, places or {}, Policy(root.rules)))
    return tuple(issue for rule in RULES for issue in rule(root, located))
