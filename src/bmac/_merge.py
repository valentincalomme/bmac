"""Merging whole files into one collection, for ``bmac build --merge``."""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

from bmac._places import Include, Place, Places, Position, places_in
from bmac.model import BookmarkFile, Item


def merge(
    files: Iterable[tuple[Path, BookmarkFile, Places]],
) -> tuple[BookmarkFile, Places]:
    """Put the entries of the files after each other, and say in which file each is written.

    The result is what a file with an ``include`` for each would give. So the settings of the
    files are left behind, because none of them can decide for the others.
    """
    items: list[Item] = []
    places: dict[Position, Place] = {}
    for source, model, known in files:
        step = Include(None, str(source))
        # A file without includes has no known places, as its entries are where they seem to be
        for (first, *rest), place in {**places_in(model.items), **known}.items():
            includes = (step, *place.includes)
            places[len(items) + first, *rest] = Place(place.path, includes)
        items.extend(model.items)
    return BookmarkFile(items=tuple(items)), places
