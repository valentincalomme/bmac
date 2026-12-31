"""TOML text to and from the authoring shape, the same shape the YAML format uses.

Reading uses the standard library's ``tomllib``. Writing needs the optional ``tomli-w``
package, installed with ``pip install 'bmac[toml]'``.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from types import ModuleType

from bmac.errors import FormatError, UnsupportedFormatError
from bmac.formats._authored import from_authored, to_authored
from bmac.model import BookmarkFile


def _tomli_w() -> ModuleType:
    try:
        # An optional dependency, so everything except writing TOML has to work without it
        # ruff: ignore[import-outside-top-level]
        import tomli_w
    except ImportError:
        msg = "writing TOML needs the toml extra: pip install 'bmac[toml]'"
        raise UnsupportedFormatError(msg) from None
    return tomli_w


@dataclass(frozen=True, slots=True)
class TomlFormat:
    """Reads and writes TOML in the authoring shape. Same flags as the YAML format."""

    icons: bool = True
    dates: bool = True

    def load(self, text: str) -> object:
        """Parse the text into the authoring tree, without validating it."""
        try:
            data = tomllib.loads(text)
        except tomllib.TOMLDecodeError as exc:
            msg = f"invalid TOML: {exc}"
            raise FormatError(msg) from None
        return data

    def read(self, text: str) -> BookmarkFile:
        return from_authored(self.load(text))

    def write(self, model: BookmarkFile) -> str:
        data = to_authored(model, icons=self.icons, dates=self.dates)
        text: str = _tomli_w().dumps(data, multiline_strings=False)
        return text
