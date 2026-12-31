"""The model to Netscape Bookmark HTML, the format every browser imports.

Output is deterministic: the same model always gives the same bytes. Nothing is
written that the model does not hold, in particular no current timestamps.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime
from html import escape

from bmac.model import Bookmark, BookmarkFile, Folder, Item, Separator

_HEADER = """<!DOCTYPE NETSCAPE-Bookmark-file-1>
<!-- This is an automatically generated file.
     It will be read and overwritten.
     DO NOT EDIT! -->
<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">
"""
_INDENT = "    "


def _timestamp(value: datetime) -> str:
    return str(int(value.timestamp()))


def _attributes(pairs: Iterable[tuple[str, str | None]], extra: Mapping[str, str]) -> str:
    """Known attributes in a fixed order, then the preserved ones sorted by name."""
    known = [(name, value) for name, value in pairs if value is not None]
    names = {name for name, _ in known}
    rest = sorted((name.upper(), value) for name, value in extra.items())
    every = known + [(name, value) for name, value in rest if name not in names]
    return "".join(f' {name}="{escape(value, quote=True)}"' for name, value in every)


def _dates(
    add_date: datetime | None, last_modified: datetime | None
) -> list[tuple[str, str | None]]:
    return [
        ("ADD_DATE", _timestamp(add_date) if add_date else None),
        ("LAST_MODIFIED", _timestamp(last_modified) if last_modified else None),
    ]


def _bookmark(item: Bookmark, pad: str) -> list[str]:
    pairs: list[tuple[str, str | None]] = [
        ("HREF", item.url),
        *_dates(item.add_date, item.last_modified),
        ("ICON", item.icon),
        ("TAGS", ",".join(item.tags) if item.tags else None),
    ]
    lines = [f"{pad}<DT><A{_attributes(pairs, item.attrs)}>{escape(item.title)}</A>"]
    if item.description:
        lines.append(f"{pad}<DD>{escape(item.description)}")
    return lines


def _folder(item: Folder, pad: str) -> list[str]:
    pairs: list[tuple[str, str | None]] = [
        *_dates(item.add_date, item.last_modified),
        ("PERSONAL_TOOLBAR_FOLDER", "true" if item.toolbar else None),
    ]
    lines = [f"{pad}<DT><H3{_attributes(pairs, item.attrs)}>{escape(item.title)}</H3>"]
    if item.description:
        lines.append(f"{pad}<DD>{escape(item.description)}")
    return lines + _list(item.items, pad)


def _item(item: Item, pad: str) -> list[str]:
    if isinstance(item, Separator):
        return [f"{pad}<HR>"]
    if isinstance(item, Folder):
        return _folder(item, pad)
    return _bookmark(item, pad)


def _list(items: Iterable[Item], pad: str) -> list[str]:
    inner = pad + _INDENT
    body = [line for item in items for line in _item(item, inner)]
    return [f"{pad}<DL><p>", *body, f"{pad}</DL><p>"]


@dataclass(frozen=True, slots=True)
class HtmlWriter:
    """Writes Netscape Bookmark HTML."""

    def write(self, model: BookmarkFile) -> str:
        title = escape(model.title)
        lines = [f"<TITLE>{title}</TITLE>", f"<H1>{title}</H1>", *_list(model.items, "")]
        return _HEADER + "\n".join(lines) + "\n"
