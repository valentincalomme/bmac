"""Format adapters. Each one converts between text and the model, nothing else."""

from __future__ import annotations

from typing import Protocol

from bmac.model import BookmarkFile


class Reader(Protocol):
    """Turns source text into a validated model."""

    def read(self, text: str) -> BookmarkFile: ...


class Writer(Protocol):
    """Turns a model into text."""

    def write(self, model: BookmarkFile) -> str: ...
