"""What changed between two bookmark collections, matched by URL."""

from __future__ import annotations

from collections.abc import Collection, Iterator, Sequence
from dataclasses import dataclass
from enum import StrEnum

from bmac.model import Bookmark, BookmarkFile, Folder, Item

TOP_LEVEL = "(top level)"


class ChangeKind(StrEnum):
    """The ways a bookmark can differ between two collections."""

    ADDED = "added"
    REMOVED = "removed"
    MOVED = "moved"
    RETITLED = "retitled"


@dataclass(frozen=True, slots=True)
class Change:
    """One difference. ``before`` and ``after`` hold the old and new folder or title."""

    kind: ChangeKind
    url: str
    title: str
    before: str = ""
    after: str = ""

    def __str__(self) -> str:
        if self.kind is ChangeKind.ADDED:
            return f"+ {self.after}: {self.title} <{self.url}>"
        if self.kind is ChangeKind.REMOVED:
            return f"- {self.before}: {self.title} <{self.url}>"
        if self.kind is ChangeKind.MOVED:
            return f"~ moved {self.title} <{self.url}>: {self.before} -> {self.after}"
        return f"~ retitled <{self.url}>: {self.before!r} -> {self.after!r}"


@dataclass(frozen=True, slots=True)
class _Seen:
    folder: str
    title: str


def _bookmarks(items: Sequence[Item], folders: Collection[str] = ()) -> Iterator[tuple[str, _Seen]]:
    for item in items:
        if isinstance(item, Folder):
            yield from _bookmarks(item.items, (*folders, item.title))
        elif isinstance(item, Bookmark):
            yield item.url, _Seen("/".join(folders) or TOP_LEVEL, item.title)


def _index(model: BookmarkFile) -> dict[str, _Seen]:
    """URL to where it first appears. Later duplicates are ignored."""
    index: dict[str, _Seen] = {}
    for url, seen in _bookmarks(model.items):
        index.setdefault(url, seen)
    return index


def diff(old: BookmarkFile, new: BookmarkFile) -> tuple[Change, ...]:
    """List added, removed, moved and retitled bookmarks, in the order of each collection."""
    before, after = _index(old), _index(new)
    changes: list[Change] = []
    for url, seen in after.items():
        if url not in before:
            changes.append(Change(ChangeKind.ADDED, url, seen.title, after=seen.folder))
    for url, seen in before.items():
        if url not in after:
            changes.append(Change(ChangeKind.REMOVED, url, seen.title, before=seen.folder))
    for url, now in after.items():
        was = before.get(url)
        if was is None:
            continue
        if was.folder != now.folder:
            changes.append(Change(ChangeKind.MOVED, url, now.title, was.folder, now.folder))
        if was.title != now.title:
            changes.append(Change(ChangeKind.RETITLED, url, now.title, was.title, now.title))
    return tuple(changes)
