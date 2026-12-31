"""YAML text to and from the authoring shape."""

from __future__ import annotations

from dataclasses import dataclass

import yaml
from yaml.composer import ComposerError

from bmac.errors import FormatError
from bmac.formats._authored import from_authored, to_authored
from bmac.model import BookmarkFile

WIDTH = 4096
"""Long enough to keep each value on one line, so that a diff shows one change as one line."""


class _Dumper(yaml.SafeDumper):
    """Indents lists, as ``bmac fmt`` and most people do."""

    def expect_block_sequence(self) -> None:
        # The original leaves out the indentation of a list in a mapping
        self.increase_indent(flow=False, indentless=False)
        self.state = self.expect_first_block_sequence_item


def _refuse_repeated_keys(document: yaml.Node) -> None:
    """Raise if a mapping has a key twice. YAML forbids it, but PyYAML keeps only the last one."""
    waiting, visited = [document], set[int]()
    while waiting:
        node = waiting.pop()
        # An alias is the same node again
        if id(node) in visited:
            continue
        visited.add(id(node))
        if isinstance(node, yaml.SequenceNode):
            waiting.extend(node.value)
        elif isinstance(node, yaml.MappingNode):
            seen: set[tuple[str, str]] = set()
            for key, value in node.value:
                waiting.append(value)
                if isinstance(key, yaml.ScalarNode):
                    if (key.tag, key.value) in seen:
                        context, problem = "in a mapping", f"key {key.value!r} appears twice"
                        raise ComposerError(context, node.start_mark, problem, key.start_mark)
                    seen.add((key.tag, key.value))


def _parse(text: str) -> object:
    """Do what ``yaml.safe_load`` does, with a check in between."""
    loader = yaml.SafeLoader(text)
    try:
        document = loader.get_single_node()
        if document is None:
            return None
        # This comes first, because constructing fills in merge keys (<<), which may repeat a key
        _refuse_repeated_keys(document)
        return loader.construct_document(document)
    finally:
        loader.dispose()


@dataclass(frozen=True, slots=True)
class YamlFormat:
    """Reads and writes the YAML authoring format.

    ``icons`` and ``dates`` control what the writer keeps. Both default to keeping
    everything, so that ``read(write(model)) == model``.
    """

    icons: bool = True
    dates: bool = True

    def load(self, text: str) -> object:
        """Parse the text into the authoring tree, without validating it."""
        try:
            data = _parse(text)
        except yaml.YAMLError as exc:
            msg = f"invalid YAML: {exc}"
            raise FormatError(msg) from None
        return data

    def read(self, text: str) -> BookmarkFile:
        return from_authored(self.load(text))

    def write(self, model: BookmarkFile) -> str:
        data = to_authored(model, icons=self.icons, dates=self.dates)
        return yaml.dump(data, Dumper=_Dumper, sort_keys=False, allow_unicode=True, width=WIDTH)
