"""The flat authoring layout: a list of bookmarks, each naming its folder by path.

```yaml
toolbar_folder: Python
bookmarks:
  - {title: Ruff, url: "https://docs.astral.sh/ruff", folder: Python}
  - {title: uv, url: "https://docs.astral.sh/uv", folder: Python/Tooling}
  - Python Package Index: https://pypi.org
```

Folders are created in the order their paths first appear. Folder titles cannot contain
``/`` and the layout has no separators; use the nested ``items`` layout for those.

Nobody writes the folders themselves, so the place of a folder is the first ``folder`` that
names it.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, MutableSequence
from dataclasses import dataclass, field
from typing import Any

import pydantic

from bmac._places import Place, Places, Position
from bmac.errors import Issue, ValidationError
from bmac.model import Bookmark, BookmarkFile, Folder, Item

SEPARATOR = "/"

Locate = Callable[[tuple[int | str, ...]], str]


@dataclass
class _Node:
    title: str
    place: Place
    entries: list[tuple[Bookmark, Place] | _Node] = field(default_factory=list)
    children: dict[str, _Node] = field(default_factory=dict)

    def folder(self, path: Iterable[str], place: Place) -> _Node:
        """The folder at a path. It is made if it isn't there yet, and ``place`` names it."""
        node = self
        for title in path:
            if title not in node.children:
                child = _Node(title, place)
                node.children[title] = child
                node.entries.append(child)
            node = node.children[title]
        return node

    def items(self, toolbar: str | None) -> tuple[Item, ...]:
        return tuple(
            Folder(title=entry.title, items=entry.items(None), toolbar=entry.title == toolbar)
            if isinstance(entry, _Node)
            else entry[0]
            for entry in self.entries
        )

    def places(self, folder: Position = ()) -> dict[Position, Place]:
        places: dict[Position, Place] = {}
        for index, entry in enumerate(self.entries):
            position = (*folder, index)
            if isinstance(entry, _Node):
                places[position] = entry.place
                places.update(entry.places(position))
            else:
                places[position] = entry[1]
        return places


def _folder_path(raw: object, where: str, issues: MutableSequence[Issue]) -> tuple[str, ...] | None:
    if raw is None:
        return ()
    if not isinstance(raw, str):
        issues.append(Issue(where, "folder must be a path such as 'Python/Tooling'"))
        return None
    parts = tuple(part.strip() for part in raw.split(SEPARATOR))
    if not raw.strip():
        return ()
    if any(not part for part in parts):
        issues.append(Issue(where, f"folder path {raw!r} has an empty part"))
        return None
    return parts


def from_flat(
    data: Mapping[str, Any],
    as_bookmark: Callable[[object], object],
    locate: Locate,
) -> tuple[BookmarkFile, Places]:
    """Build the model from a flat file, and say where in the list each entry is written.

    ``as_bookmark`` turns one authored entry into the model's tagged form (it expands the
    ``Title: url`` shorthand), and ``locate`` formats a validation location as a path.
    """
    rest = dict(data)
    entries = rest.pop("bookmarks")
    toolbar = rest.pop("toolbar_folder", None)
    issues: list[Issue] = []
    if not isinstance(entries, list):
        raise ValidationError((Issue("bookmarks", "bookmarks must be a list"),))
    if toolbar is not None and not isinstance(toolbar, str):
        issues.append(Issue("toolbar_folder", "toolbar_folder must be a folder title"))
    tree = _Node("", Place("bookmarks"))
    for index, entry in enumerate(entries):
        where = f"bookmarks[{index}]"
        fields = dict(entry) if isinstance(entry, Mapping) else None
        path = _folder_path(fields.pop("folder", None), f"{where}.folder", issues) if fields else ()
        tagged = as_bookmark(fields if fields is not None else entry)
        if not isinstance(tagged, Mapping) or tagged.get("type") != "bookmark":
            issues.append(Issue(where, "expected a bookmark: a mapping with url, or 'Title: url'"))
            continue
        try:
            bookmark = Bookmark.model_validate(tagged)
        except pydantic.ValidationError as exc:
            issues.extend(
                Issue(f"{where}.{locate(err['loc'])}", err["msg"].removeprefix("Value error, "))
                for err in exc.errors()
            )
            continue
        if path is not None:
            folder = tree.folder(path, Place(f"{where}.folder"))
            folder.entries.append((bookmark, Place(where)))
    if isinstance(toolbar, str) and toolbar not in tree.children:
        issues.append(Issue("toolbar_folder", f"no top-level folder is called {toolbar!r}"))
    if issues:
        raise ValidationError(tuple(issues))
    try:
        settings = BookmarkFile.model_validate(rest)
    except pydantic.ValidationError as exc:
        located = tuple(
            Issue(locate(err["loc"]), err["msg"].removeprefix("Value error, "))
            for err in exc.errors()
        )
        raise ValidationError(located) from None
    return settings.model_copy(update={"items": tree.items(toolbar)}), tree.places()
