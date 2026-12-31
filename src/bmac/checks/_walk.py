"""Depth-first traversal that pairs every item with its location path and its rules."""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass, field

from bmac._places import Place, Places, Position, place_of
from bmac.model import Folder, Item, Rules


@dataclass(frozen=True, slots=True)
class Policy:
    """The rules that count in one folder, and which folder each of them comes from."""

    rules: Rules
    folders: Mapping[str, Place] = field(default_factory=dict)
    """The folder that sets a rule, by the name of the rule. Without one, the file does."""

    def inside(self, folder: Folder, place: Place) -> Policy:
        """The rules in a folder: its own, and for the rest those of what is around it."""
        # A rule that is null in the file says nothing, just like one that isn't there
        own = {
            name: value
            for name in folder.rules.model_fields_set
            if (value := getattr(folder.rules, name)) is not None
        }
        return Policy(
            self.rules.model_copy(update=own), {**self.folders, **dict.fromkeys(own, place)}
        )

    def name(self, rule: str, reader: Place) -> str:
        """Where a rule is written, for a message about the entry at ``reader``."""
        folder = self.folders.get(rule)
        if folder is None:
            return f"rules.{rule}"
        return Place(f"{folder.path}.rules.{rule}", folder.includes).seen_from(reader)


@dataclass(frozen=True, slots=True)
class Located:
    """An item, its place in the source, how deep it sits (0 = top level), and its rules."""

    item: Item
    place: Place
    depth: int
    policy: Policy

    @property
    def path(self) -> str:
        """The place as the location of an issue."""
        return str(self.place)

    @property
    def rules(self) -> Rules:
        """The rules that count for this item."""
        return self.policy.rules

    def rule_name(self, rule: str) -> str:
        """Where a rule for this item is written."""
        return self.policy.name(rule, self.place)


def walk(
    items: Iterable[Item], places: Places, policy: Policy, folder: Position = ()
) -> Iterator[Located]:
    """Yield every item in document order, folders before their contents."""
    for index, item in enumerate(items):
        position = (*folder, index)
        place = place_of(position, places)
        yield Located(item, place, len(folder), policy)
        if isinstance(item, Folder):
            yield from walk(item.items, places, policy.inside(item, place), position)
