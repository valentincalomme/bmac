"""Chrome's internal ``Bookmarks`` file (JSON, in the profile folder) to the model.

The three roots become top-level folders: ``bookmark_bar`` (the toolbar), ``other`` and
``synced`` (mobile). Empty roots are left out. Times are microseconds since 1601-01-01 UTC.
Chrome's internal ids, GUIDs, last-used dates and ``meta_info`` are not kept.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

import pydantic

from bmac.errors import FormatError, Issue, ValidationError
from bmac.model import Bookmark, BookmarkFile, Folder, Item

_EPOCH = datetime(1601, 1, 1, tzinfo=UTC)
_ROOTS = ("bookmark_bar", "other", "synced")


def _time(raw: object) -> datetime | None:
    """Chrome time (microseconds since 1601, as a string) to a datetime, whole seconds only."""
    if not isinstance(raw, str | int) or not str(raw).isdigit() or int(raw) == 0:
        return None
    moment = _EPOCH + timedelta(microseconds=int(raw))
    return moment.replace(microsecond=0)


def _node(node: Mapping[str, Any], path: str) -> Item:
    kind = node.get("type")
    try:
        if kind == "folder":
            children = node.get("children", [])
            if not isinstance(children, list):
                raise ValidationError((Issue(f"{path}.children", "must be a list"),))
            return Folder(
                title=str(node.get("name", "")),
                items=tuple(
                    _node(child, f"{path}.children[{i}]") for i, child in enumerate(children)
                ),
                add_date=_time(node.get("date_added")),
                last_modified=_time(node.get("date_modified")),
            )
        if kind == "url":
            return Bookmark(
                title=str(node.get("name", "")),
                url=str(node.get("url", "")),
                add_date=_time(node.get("date_added")),
            )
    except pydantic.ValidationError as exc:
        issues = tuple(
            Issue(
                f"{path}.{'.'.join(map(str, err['loc']))}", err["msg"].removeprefix("Value error, ")
            )
            for err in exc.errors()
        )
        raise ValidationError(issues) from None
    raise ValidationError((Issue(f"{path}.type", f"unknown node type {kind!r}"),))


@dataclass(frozen=True, slots=True)
class ChromeJsonReader:
    """Reads the ``Bookmarks`` file from a Chrome profile (Chromium-based browsers use the same)."""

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
        items: list[Item] = []
        for name in _ROOTS:
            root = roots.get(name)
            if not isinstance(root, Mapping) or not root.get("children"):
                continue
            folder = _node(root, f"roots.{name}")
            if isinstance(folder, Folder) and name == "bookmark_bar":
                folder = folder.model_copy(update={"toolbar": True})
            items.append(folder)
        return BookmarkFile(title="Bookmarks", items=tuple(items))
