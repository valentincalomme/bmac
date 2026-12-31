"""Splitting a collection across files with ``include:`` entries.

An entry ``{include: other.yaml}`` in any ``items`` list is replaced by the ``items`` of
that file, which is read relative to the including file. A flat file gives the folders
that its ``bookmarks`` name. Included files can include others. A pattern such as
``links/*.yaml`` includes every file that it matches. With ``as_folder: true`` next to
``include``, each file becomes one folder instead, named by its own title. Cycles,
missing files and invalid included files fail with the location of the ``include`` entry.

Settings such as ``output`` and ``rules`` count only in the file that is built, so an
included file can have its own without changing the whole collection.
"""

from __future__ import annotations

import glob
from collections.abc import Callable, Collection, Iterable, Mapping
from pathlib import Path
from typing import Any, Protocol

from bmac._places import Include, Place, Places, Position, places_in
from bmac.errors import FormatError, Issue, ValidationError
from bmac.formats._authored import SEPARATOR, from_authored, to_authored
from bmac.model import BookmarkFile

INCLUDE = "include"
AS_FOLDER = "as_folder"
_LISTS = frozenset({"items", "bookmarks"})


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


def _matches(pattern: str, source: Path) -> list[Path]:
    """The files that an ``include`` in ``source`` names, always in the same order."""
    exact = source.parent / pattern
    if exact.exists() or not glob.has_magic(pattern):
        return [exact]
    # Unlike Path.glob, it leaves out hidden files, also those that ** would find
    # ruff: ignore[glob]
    names = glob.glob(pattern, root_dir=source.parent, recursive=True)
    found = {source.parent / name for name in names}
    itself = source.resolve()
    # Sorted as text with slashes, because Windows sorts paths without regard to capitals
    return sorted(
        (path for path in found if path.is_file() and path.resolve() != itself),
        key=Path.as_posix,
    )


def _without_rules(entry: object) -> object:
    """Leave out the rules of a folder. An included file can't relax those of the main file."""
    if not isinstance(entry, Mapping) or not isinstance(entry.get("items"), list):
        return entry
    kept = {key: value for key, value in entry.items() if key != "rules"}
    return {**kept, "items": [_without_rules(child) for child in entry["items"]]}


class _Resolver:
    def __init__(self, loader_for: LoaderFor, read_text: Callable[[Path], str]) -> None:
        self.loader_for = loader_for
        self.read_text = read_text

    def entries_of(
        self, target: Path, where: str, stack: Collection[Path], *, as_folder: bool
    ) -> tuple[list[Any], Places]:
        """What an included file adds, in the authoring shape: its items, or one folder.

        Also returns the places of its items, by their position in what it adds.
        """
        if target.is_dir():
            msg = f"{target} is a folder; use a pattern such as {target.name}/*.yaml for its files"
            raise ValidationError((Issue(where, msg),))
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
        if not isinstance(data, Mapping) or _LISTS.isdisjoint(data):
            msg = f"{target.name} needs a list of items or bookmarks to be included"
            raise ValidationError((Issue(where, msg),))
        try:
            model, places = self.model(data, target, (*stack, resolved))
        except ValidationError as exc:
            located = tuple(
                Issue(where, f"in {target.name}: {issue.path}: {issue.message}")
                for issue in exc.issues
            )
            raise ValidationError(located) from None
        # Its settings are left behind, as they are for when this file is built by itself
        items = [_without_rules(entry) for entry in to_authored(model)["items"]]
        if not as_folder:
            return items, places
        if "title" not in data:
            # The default title says nothing about this file, so it can't name a folder
            msg = f"{target.name} needs a title to be included as a folder"
            raise ValidationError((Issue(where, msg),))
        inside: Places = {(0, *position): place for position, place in places.items()}
        return [{"title": model.title, "items": items}], inside

    def splice(
        self,
        items: Iterable[Any],
        base: Path,
        where: str,
        stack: Collection[Path],
        folder: Position = (),
    ) -> tuple[list[Any], Places]:
        """The items with every include replaced, and the place of each entry.

        ``where`` is the path of the list as written, and ``folder`` its position when merged.
        """
        out: list[Any] = []
        places: dict[Position, Place] = {}
        for index, entry in enumerate(items):
            here = f"{where}[{index}]"
            position = (*folder, len(out))
            if _is_include(entry):
                name = entry[INCLUDE]
                if not isinstance(name, str):
                    raise ValidationError((Issue(f"{here}.include", "must be a file path"),))
                as_folder = entry.get(AS_FOLDER, False)
                if not isinstance(as_folder, bool):
                    raise ValidationError((Issue(f"{here}.as_folder", "must be true or false"),))
                targets = _matches(name, base)
                if not targets:
                    msg = f"no file matches {name}"
                    raise ValidationError((Issue(f"{here}.include", msg),))
                for target in targets:
                    included, inner = self.entries_of(
                        target, f"{here}.include", stack, as_folder=as_folder
                    )
                    if as_folder:
                        places[*folder, len(out)] = Place(here)
                    step = Include(here, target.name)
                    for (first, *rest), place in inner.items():
                        places[*folder, len(out) + first, *rest] = Place(
                            place.path, (step, *place.includes)
                        )
                    out.extend(included)
                continue
            places[position] = Place(here)
            if isinstance(entry, Mapping) and isinstance(entry.get("items"), list):
                children, inner = self.splice(
                    entry["items"], base, f"{here}.items", stack, position
                )
                places.update(inner)
                out.append({**entry, "items": children})
            else:
                out.append(entry)
        return out, places

    def model(
        self, data: Mapping[str, Any], source: Path, stack: Collection[Path]
    ) -> tuple[BookmarkFile, Places]:
        items = data.get("items")
        if not isinstance(items, list):
            # A flat file. Its places say in which file an entry is, once another includes it.
            model = from_authored(data)
            return model, places_in(model.items)
        from_authored({**data, "items": _with_placeholders(items)})  # errors at written paths
        merged, places = self.splice(items, source, "items", stack)
        return from_authored({**data, "items": merged}), places


def read_with_includes(
    source: Path, loader: TreeLoader, loader_for: LoaderFor, read_text: Callable[[Path], str]
) -> tuple[BookmarkFile, Places]:
    """Read a text source, replacing every ``include`` entry with the included items.

    Also returns where each entry is written, for messages about the merged collection.
    """
    data = loader.load(read_text(source))
    if not isinstance(data, Mapping):
        return from_authored(data), {}
    return _Resolver(loader_for, read_text).model(data, source, (source.resolve(),))
