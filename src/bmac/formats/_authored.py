"""The human authoring shape, shared by every text format, to and from the model.

In the authoring shape an entry's kind comes from its shape:

* a mapping with ``url`` is a bookmark;
* a mapping with ``items`` is a folder;
* a one-key mapping whose value is a string is a bookmark (``Title: url``);
* the string ``---`` is a separator.

Errors are reported with paths into the authored structure, such as ``items[1].items[3].url``.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, MutableMapping, MutableSequence
from typing import Any

import pydantic

from bmac._places import Places
from bmac.errors import Issue, ValidationError
from bmac.formats._flat import from_flat
from bmac.model import Bookmark, BookmarkFile, Folder, Item, Rules, Separator

SEPARATOR = "---"
_TAGS = frozenset({"bookmark", "folder", "separator"})
_FIELDS = frozenset(Bookmark.model_fields) | frozenset(Folder.model_fields)


def is_shorthand(entry: Mapping[Any, Any]) -> bool:
    """Whether an entry is a bookmark written as ``Title: url``."""
    if len(entry) != 1:
        return False
    ((key, value),) = entry.items()
    title_ok = isinstance(key, str | int | float) and not isinstance(key, bool)
    return title_ok and str(key) not in _FIELDS and isinstance(value, str)


def _normalize_entry(entry: object, path: str, issues: MutableSequence[Issue]) -> object:
    """Rewrite one authored entry into the model's tagged form, collecting shape errors."""
    if entry == SEPARATOR:
        return {"type": "separator"}
    if isinstance(entry, Mapping):
        return _normalize_mapping(entry, path, issues)
    issues.append(Issue(path, f"expected a bookmark, a folder or {SEPARATOR!r}, got {entry!r}"))
    return entry


def _normalize_mapping(
    entry: Mapping[Any, Any], path: str, issues: MutableSequence[Issue]
) -> object:
    if "type" in entry:
        return _with_items(dict(entry), path, issues)
    has_url, has_items = "url" in entry, "items" in entry
    if has_url and has_items:
        issues.append(Issue(path, "an entry cannot have both url and items"))
        return entry
    if has_url:
        return {"type": "bookmark", **entry}
    if has_items:
        return _with_items({"type": "folder", **entry}, path, issues)
    if is_shorthand(entry):
        ((title, url),) = entry.items()
        return {"type": "bookmark", "title": str(title), "url": url}
    issues.append(Issue(path, "expected url (bookmark), items (folder) or 'Title: url'"))
    return entry


def _with_items(
    node: MutableMapping[str, Any], path: str, issues: MutableSequence[Issue]
) -> MutableMapping[str, Any]:
    if "items" not in node:
        return node
    items = node["items"]
    items_path = f"{path}.items" if path else "items"
    if items is None:
        node["items"] = []
    elif not isinstance(items, list):
        issues.append(Issue(items_path, "items must be a list"))
    else:
        node["items"] = [
            _normalize_entry(child, f"{items_path}[{i}]", issues) for i, child in enumerate(items)
        ]
    return node


def _format_loc(loc: Iterable[int | str]) -> str:
    parts: list[str] = []
    previous: int | str | None = None
    for element in loc:
        if isinstance(element, int):
            parts.append(f"[{element}]")
        elif not (isinstance(previous, int) and element in _TAGS):
            parts.append(f".{element}" if parts else element)
        previous = element
    return "".join(parts)


_RENAMED = {
    "allow_duplicates": "write duplicates: warning under rules",
    "allow_schemes": "list every scheme that you use in schemes, under rules",
}
"""Settings of 0.1.0rc0, and what replaces them."""


def from_authored(data: object) -> BookmarkFile:
    """Validate an authored tree (as loaded from YAML or similar) into the model."""
    model, _ = from_authored_with_places(data)
    return model


def from_authored_with_places(data: object) -> tuple[BookmarkFile, Places]:
    """Do what ``from_authored`` does, and also say where each entry of a flat file is written.

    A nested file has no known places, because its entries are counted as in the model.
    """
    if not isinstance(data, Mapping):
        raise ValidationError((Issue("", "the file must be a mapping with an items list"),))
    if renamed := [key for key in _RENAMED if key in data]:
        raise ValidationError(
            tuple(Issue(key, f"no longer a setting; {_RENAMED[key]}") for key in renamed)
        )
    if "bookmarks" in data:
        if "items" in data:
            msg = "use either items (nested) or bookmarks (flat), not both"
            raise ValidationError((Issue("bookmarks", msg),))
        return from_flat(data, lambda entry: _normalize_entry(entry, "", []), _format_loc)
    issues: list[Issue] = []
    root = _with_items(dict(data), "", issues)
    if issues:
        raise ValidationError(tuple(issues))
    try:
        return BookmarkFile.model_validate(root), {}
    except pydantic.ValidationError as exc:
        located = tuple(
            Issue(_format_loc(err["loc"]), err["msg"].removeprefix("Value error, "))
            for err in exc.errors()
        )
        raise ValidationError(located) from None


def _put(out: MutableMapping[str, Any], key: str, value: object, default: object = None) -> None:
    if value != default:
        out[key] = list(value) if isinstance(value, tuple) else value


def _bookmark(item: Bookmark, *, icons: bool, dates: bool) -> object:
    if item == Bookmark(title=item.title, url=item.url) and is_shorthand({item.title: item.url}):
        return {item.title: item.url}
    out: dict[str, Any] = {"title": item.title, "url": item.url}
    _put(out, "tags", item.tags, ())
    _put(out, "description", item.description)
    if dates:
        _put(out, "add_date", item.add_date)
        _put(out, "last_modified", item.last_modified)
    if icons:
        _put(out, "icon", item.icon)
    _put(out, "attrs", dict(item.attrs), {})
    return out


def _rules(rules: Rules) -> dict[str, Any]:
    """The rules that are set, also to a default: a folder can go back to it that way."""
    out: dict[str, Any] = {}
    for name in Rules.model_fields:
        if name in rules.model_fields_set:
            _put(out, name, getattr(rules, name))
    return out


def _folder(item: Folder, *, icons: bool, dates: bool) -> dict[str, Any]:
    out: dict[str, Any] = {"title": item.title}
    _put(out, "toolbar", item.toolbar, default=False)
    _put(out, "rules", _rules(item.rules), {})
    _put(out, "description", item.description)
    if dates:
        _put(out, "add_date", item.add_date)
        _put(out, "last_modified", item.last_modified)
    _put(out, "attrs", dict(item.attrs), {})
    out["items"] = [_item(child, icons=icons, dates=dates) for child in item.items]
    return out


def _item(item: Item, *, icons: bool, dates: bool) -> object:
    if isinstance(item, Separator):
        return SEPARATOR
    if isinstance(item, Folder):
        return _folder(item, icons=icons, dates=dates)
    return _bookmark(item, icons=icons, dates=dates)


def to_authored(model: BookmarkFile, *, icons: bool = True, dates: bool = True) -> dict[str, Any]:
    """Turn the model into the compact authoring shape. Lossless with the default flags."""
    out: dict[str, Any] = {"title": model.title}
    _put(out, "output", model.output)
    _put(out, "root", model.root)
    _put(out, "rules", _rules(model.rules), {})
    out["items"] = [_item(item, icons=icons, dates=dates) for item in model.items]
    return out


__all__ = ["SEPARATOR", "from_authored", "from_authored_with_places", "is_shorthand", "to_authored"]
