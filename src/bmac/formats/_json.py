"""JSON text to and from the authoring shape, the same shape the YAML format uses."""

from __future__ import annotations

import json
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from bmac.errors import FormatError
from bmac.formats._authored import from_authored, to_authored
from bmac.model import BookmarkFile


def _encode(value: datetime) -> str:
    """Write a date, the only value in the authoring tree that JSON has no type for."""
    return value.isoformat()


def _unique(pairs: Iterable[tuple[str, Any]]) -> dict[str, Any]:
    """Refuse a key that appears twice, because Python would only keep the last one."""
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            msg = f"invalid JSON: key {key!r} appears twice in one object"
            raise FormatError(msg)
        result[key] = value
    return result


@dataclass(frozen=True, slots=True)
class JsonFormat:
    """Reads and writes JSON in the authoring shape. Same flags as the YAML format."""

    icons: bool = True
    dates: bool = True

    def load(self, text: str) -> object:
        """Parse the text into the authoring tree, without validating it."""
        try:
            data = json.loads(text, object_pairs_hook=_unique)
        except json.JSONDecodeError as exc:
            msg = f"invalid JSON: {exc}"
            raise FormatError(msg) from None
        return data

    def read(self, text: str) -> BookmarkFile:
        return from_authored(self.load(text))

    def write(self, model: BookmarkFile) -> str:
        data = to_authored(model, icons=self.icons, dates=self.dates)
        return json.dumps(data, indent=2, ensure_ascii=False, default=_encode) + "\n"
