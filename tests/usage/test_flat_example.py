"""The flat-layout example in the docs describes the nested example's bookmarks."""

from __future__ import annotations

from bmac import Folder, Item, Separator, read_file
from tests.usage.conftest import FILES


def _without_separators(items: tuple[Item, ...]) -> tuple[Item, ...]:
    kept: list[Item] = []
    for item in items:
        if isinstance(item, Folder):
            kept.append(item.model_copy(update={"items": _without_separators(item.items)}))
        elif not isinstance(item, Separator):
            kept.append(item)
    return tuple(kept)


def test_flat_example_matches_the_nested_one_without_separators() -> None:
    nested = read_file(FILES / "bookmarks.yaml")
    expected = nested.model_copy(update={"items": _without_separators(nested.items)})
    assert read_file(FILES / "flat.yaml") == expected
