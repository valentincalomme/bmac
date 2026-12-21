"""Depth-first traversal that pairs every item with its location path."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from dataclasses import dataclass

from bmac.model import Folder, Item


@dataclass(frozen=True, slots=True)
class Located:
    """An item, its path in the source, and how deep it sits (0 = top level)."""

    item: Item
    path: str
    depth: int


def walk(items: Sequence[Item], prefix: str = "items", depth: int = 0) -> Iterator[Located]:
    """Yield every item in document order, folders before their contents."""
    for index, item in enumerate(items):
        path = f"{prefix}[{index}]"
        yield Located(item, path, depth)
        if isinstance(item, Folder):
            yield from walk(item.items, f"{path}.items", depth + 1)
