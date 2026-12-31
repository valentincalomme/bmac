"""What every format adapter offers. A format can read, write or do both."""

from __future__ import annotations

from typing import Protocol

from bmac.model import BookmarkFile


class Reader(Protocol):
    """Turns source text into a validated model."""

    def read(self, text: str) -> BookmarkFile:
        """Read the text, or raise a ``BmacError`` that says what is wrong with it."""
        ...


class Writer(Protocol):
    """Turns a model into text."""

    def write(self, model: BookmarkFile) -> str:
        """Write the model as text. The same model always gives the same text."""
        ...
