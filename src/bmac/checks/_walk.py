"""Depth-first traversal that pairs every item with its location path."""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import dataclass

from bmac._places import Place, Places, Position, place_of
from bmac.model import Folder, Item


@dataclass(frozen=True, slots=True)
class Located:
    """An item, its place in the source, and how deep it sits (0 = top level)."""

    item: Item
    place: Place
    depth: int

    @property
    def path(self) -> str:
        """The place as the location of an issue."""
        return str(self.place)


def walk(items: Iterable[Item], places: Places, folder: Position = ()) -> Iterator[Located]:
    """Yield every item in document order, folders before their contents."""
    for index, item in enumerate(items):
        position = (*folder, index)
        yield Located(item, place_of(position, places), len(folder))
        if isinstance(item, Folder):
            yield from walk(item.items, places, position)
