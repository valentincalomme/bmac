"""Chrome's internal ``Bookmarks`` file (JSON, in the profile folder) to the model.

The three roots become top-level folders: ``bookmark_bar`` (the toolbar), ``other`` and
``synced`` (mobile). Empty roots are left out. Times are microseconds since 1601-01-01 UTC.
Chrome's internal ids, GUIDs, last-used dates and ``meta_info`` are not kept.
"""

from __future__ import annotations

import json
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

import pydantic

from bmac.errors import FormatError, Issue, OnSkip, ValidationError
from bmac.model import Bookmark, BookmarkFile, Folder, Item

_EPOCH = datetime(1601, 1, 1, tzinfo=UTC)
_ROOTS = ("bookmark_bar", "other", "synced")


def _time(raw: object) -> datetime | None:
    """Chrome time (microseconds since 1601, as a string) to a datetime, whole seconds only."""
    if not isinstance(raw, str | int) or not str(raw).isdigit() or int(raw) == 0:
        return None
    moment = _EPOCH + timedelta(microseconds=int(raw))
    return moment.replace(microsecond=0)


def _children(node: Mapping[str, Any], path: str, report: OnSkip) -> tuple[Item, ...]:
    """The items in a folder. Leaves out the invalid ones, and reports each with its path."""
    children = node.get("children", [])
    if not isinstance(children, list):
        report(Issue(f"{path}.children", "must be a list"))
        return ()
    items: list[Item] = []
    for index, child in enumerate(children):
        here = f"{path}.children[{index}]"
        try:
            items.extend(_node(child, here, report))
        except pydantic.ValidationError as exc:
            for err in exc.errors():
                where = f"{here}.{'.'.join(map(str, err['loc']))}"
                report(Issue(where, err["msg"].removeprefix("Value error, ")))
    return tuple(items)


def _node(node: Mapping[str, Any], path: str, report: OnSkip) -> Iterator[Item]:
    """The item that a node describes, or nothing if bmac doesn't know its type."""
    kind = node.get("type")
    if kind == "folder":
        yield Folder(
            title=str(node.get("name", "")),
            items=_children(node, path, report),
            add_date=_time(node.get("date_added")),
            last_modified=_time(node.get("date_modified")),
        )
    elif kind == "url":
        yield Bookmark(
            title=str(node.get("name", "")),
            url=str(node.get("url", "")),
            add_date=_time(node.get("date_added")),
        )
    else:
        report(Issue(f"{path}.type", f"unknown node type {kind!r}"))


@dataclass(frozen=True, slots=True)
class ChromeJsonReader:
    """Reads the ``Bookmarks`` file from a Chrome profile (Chromium-based browsers use the same).

    ``on_skip`` works as it does for ``HtmlReader``.
    """

    on_skip: OnSkip | None = None

    def read(self, text: str) -> BookmarkFile:
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            msg = f"invalid JSON: {exc}"
            raise FormatError(msg) from None
        roots = data.get("roots") if isinstance(data, Mapping) else None
        if not isinstance(roots, Mapping):
            msg = "no 'roots' found; is this Chrome's Bookmarks file?"
            raise FormatError(msg)
        problems: list[Issue] = []
        report = self.on_skip or problems.append
        items: list[Item] = []
        for name in _ROOTS:
            root = roots.get(name)
            if not isinstance(root, Mapping) or not root.get("children"):
                continue
            for folder in _node(root, f"roots.{name}", report):
                toolbar = {"toolbar": True} if name == "bookmark_bar" else {}
                items.append(folder.model_copy(update=toolbar))
        if problems:
            raise ValidationError(problems)
        return BookmarkFile(title="Bookmarks", items=tuple(items))
