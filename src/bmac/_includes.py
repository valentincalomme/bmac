"""Splitting a collection across files with ``include:`` entries.

An entry ``{include: other.yaml}`` in any ``items`` list is replaced by the ``items`` of
that file, which is read relative to the including file. A flat file gives the folders
that its ``bookmarks`` name. Included files can include others. With ``as_folder: true``
next to ``include``, the file becomes one folder instead, named by its own title. Cycles,
missing files and invalid included files fail with the location of the ``include`` entry.
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Iterable, Mapping
from pathlib import Path
from typing import Any, Protocol

from bmac.errors import FormatError, Issue, ValidationError
from bmac.formats._authored import SEPARATOR, from_authored, to_authored
from bmac.model import BookmarkFile

INCLUDE = "include"
AS_FOLDER = "as_folder"
_LISTS = frozenset({"items", "bookmarks"})
_ALLOWED_IN_INCLUDED = _LISTS | {"title", "toolbar_folder"}


class TreeLoader(Protocol):
    """A text format that can parse its text into the authoring tree."""

    def load(self, text: str) -> object: ...


class LoaderFor(Protocol):
    def __call__(self, path: Path) -> TreeLoader | None: ...


def _is_include(entry: object) -> bool:
    return isinstance(entry, Mapping) and INCLUDE in entry and set(entry) <= {INCLUDE, AS_FOLDER}


def _with_placeholders(items: Iterable[Any]) -> list[Any]:
    """Each include stands for one entry, so validation paths match the file as written."""
    out: list[Any] = []
    for entry in items:
        if _is_include(entry):
            out.append(SEPARATOR)
        elif isinstance(entry, Mapping) and isinstance(entry.get("items"), list):
            out.append({**entry, "items": _with_placeholders(entry["items"])})
        else:
            out.append(entry)
    return out


class _Resolver:
    def __init__(self, loader_for: LoaderFor, read_text: Callable[[Path], str]) -> None:
        self.loader_for = loader_for
        self.read_text = read_text

    def entries_of(
        self, target: Path, where: str, stack: Collection[Path], *, as_folder: bool
    ) -> list[Any]:
        """What an included file adds, in the authoring shape: its items, or one folder."""
        if not target.is_file():
            raise ValidationError((Issue(where, f"included file {target} does not exist"),))
        resolved = target.resolve()
        if resolved in stack:
            chain = " -> ".join(p.name for p in (*stack, resolved))
            raise ValidationError((Issue(where, f"include cycle: {chain}"),))
        loader = self.loader_for(target)
        if loader is None:
            msg = f"{target.name} can't be included; use a YAML, TOML or JSON file"
            raise ValidationError((Issue(where, msg),))
        try:
            data = loader.load(self.read_text(target))
        except FormatError as exc:
            raise ValidationError((Issue(where, f"in {target.name}: {exc}"),)) from None
        extra = sorted(set(data) - _ALLOWED_IN_INCLUDED) if isinstance(data, Mapping) else []
        if not isinstance(data, Mapping) or _LISTS.isdisjoint(data) or extra:
            msg = f"{target.name} must hold only items or bookmarks (and a title) to be included"
            raise ValidationError((Issue(where, msg),))
        try:
            model = self.model(data, target, (*stack, resolved))
        except ValidationError as exc:
            located = tuple(
                Issue(where, f"in {target.name}: {issue.path}: {issue.message}")
                for issue in exc.issues
            )
            raise ValidationError(located) from None
        items: list[Any] = to_authored(model)["items"]
        if not as_folder:
            return items
        if "title" not in data:
            # The default title says nothing about this file, so it can't name a folder
            msg = f"{target.name} needs a title to be included as a folder"
            raise ValidationError((Issue(where, msg),))
        return [{"title": model.title, "items": items}]

    def splice(
        self, items: Iterable[Any], base: Path, where: str, stack: Collection[Path]
    ) -> list[Any]:
        out: list[Any] = []
        for index, entry in enumerate(items):
            here = f"{where}[{index}]"
            if _is_include(entry):
                name = entry[INCLUDE]
                if not isinstance(name, str):
                    raise ValidationError((Issue(f"{here}.include", "must be a file path"),))
                as_folder = entry.get(AS_FOLDER, False)
                if not isinstance(as_folder, bool):
                    raise ValidationError((Issue(f"{here}.as_folder", "must be true or false"),))
                target = base.parent / name
                out.extend(self.entries_of(target, f"{here}.include", stack, as_folder=as_folder))
            elif isinstance(entry, Mapping) and isinstance(entry.get("items"), list):
                children = self.splice(entry["items"], base, f"{here}.items", stack)
                out.append({**entry, "items": children})
            else:
                out.append(entry)
        return out

    def model(self, data: Mapping[str, Any], source: Path, stack: Collection[Path]) -> BookmarkFile:
        items = data.get("items")
        if not isinstance(items, list):
            return from_authored(data)
        from_authored({**data, "items": _with_placeholders(items)})  # errors at written paths
        return from_authored({**data, "items": self.splice(items, source, "items", stack)})


def read_with_includes(
    source: Path, loader: TreeLoader, loader_for: LoaderFor, read_text: Callable[[Path], str]
) -> BookmarkFile:
    """Read a text source, replacing every ``include`` entry with the included items."""
    data = loader.load(read_text(source))
    if not isinstance(data, Mapping):
        return from_authored(data)
    return _Resolver(loader_for, read_text).model(data, source, (source.resolve(),))
