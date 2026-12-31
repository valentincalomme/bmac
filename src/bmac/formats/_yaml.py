"""YAML text to and from the authoring shape."""

from __future__ import annotations

from dataclasses import dataclass

import yaml

from bmac.errors import FormatError
from bmac.formats._authored import from_authored, to_authored
from bmac.model import BookmarkFile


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
            data = yaml.safe_load(text)
        except yaml.YAMLError as exc:
            msg = f"invalid YAML: {exc}"
            raise FormatError(msg) from None
        return data

    def read(self, text: str) -> BookmarkFile:
        return from_authored(self.load(text))

    def write(self, model: BookmarkFile) -> str:
        data = to_authored(model, icons=self.icons, dates=self.dates)
        return yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=100)
