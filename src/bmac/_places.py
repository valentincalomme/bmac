"""Where the entries of a collection are written, when ``include`` spreads it over files.

Merging the files gives the entries new numbers, which nobody wrote. A ``Place`` keeps the
number in the file itself, so that a message can lead the author there.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass

from bmac.model import Folder, Item

Position = tuple[int, ...]
"""The index of an entry in the merged collection, after those of the folders around it."""


@dataclass(frozen=True, slots=True)
class Include:
    """An ``include`` entry: its path in the file that has it, and the file that it names.

    There is no path if the file was named on the command line, and not in another file.
    """

    path: str | None
    file: str

    def __str__(self) -> str:
        """Lead into the file, as the first part of the location of an issue."""
        entry = "" if self.path is None else f"{self.path}.include: "
        return f"{entry}in {self.file}: "


@dataclass(frozen=True, slots=True)
class Place:
    """The path of an entry in its own file, and the includes that lead there."""

    path: str
    includes: tuple[Include, ...] = ()

    def __str__(self) -> str:
        """Lead from the main file to the entry, as errors in an included file do."""
        return "".join(str(step) for step in self.includes) + self.path

    def seen_from(self, other: Place) -> str:
        """Name this place in a message about ``other``, with the file only if it differs."""
        # An include can name the same file twice, so the file alone doesn't tell them apart
        if self.includes == other.includes:
            return self.path
        file = self.includes[-1].file if self.includes else "the main file"
        return f"{self.path} in {file}"


Places = Mapping[Position, Place]


def place_of(position: Position, places: Places) -> Place:
    """The known place of an entry, or else its position, for a nested file without includes."""
    return places.get(position) or Place(".".join(f"items[{index}]" for index in position))


def places_in(items: Iterable[Item], folder: Position = ()) -> dict[Position, Place]:
    """The place of each entry of one file by itself, counted as in the model."""
    places: dict[Position, Place] = {}
    for index, item in enumerate(items):
        position = (*folder, index)
        places[position] = place_of(position, {})
        if isinstance(item, Folder):
            places.update(places_in(item.items, position))
    return places
