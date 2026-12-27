"""JSON text to and from the authoring shape, the same shape the YAML format uses."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime

from bmac.errors import FormatError
from bmac.formats._authored import from_authored, to_authored
from bmac.model import BookmarkFile


def _encode(value: object) -> str:
    if isinstance(value, datetime):
        return value.isoformat()
    msg = f"cannot encode {type(value).__name__} as JSON"
    raise TypeError(msg)


@dataclass(frozen=True, slots=True)
class JsonFormat:
    """Reads and writes JSON in the authoring shape. Same flags as the YAML format."""

    icons: bool = True
    dates: bool = True

    def load(self, text: str) -> object:
        """Parse the text into the authoring tree, without validating it."""
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise FormatError(f"invalid JSON: {exc}") from None
        return data

    def read(self, text: str) -> BookmarkFile:
        return from_authored(self.load(text))

    def write(self, model: BookmarkFile) -> str:
        data = to_authored(model, icons=self.icons, dates=self.dates)
        return json.dumps(data, indent=2, ensure_ascii=False, default=_encode) + "\n"
