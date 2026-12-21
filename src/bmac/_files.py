"""Choosing a format by file extension, and reading or writing files with it."""

from __future__ import annotations

from pathlib import Path
from typing import TypeVar

from bmac.errors import UnsupportedFormatError
from bmac.formats import Reader, Writer
from bmac.formats._html_writer import HtmlWriter
from bmac.formats._yaml import YamlFormat
from bmac.model import BookmarkFile

_READERS: dict[str, Reader] = {".yaml": YamlFormat(), ".yml": YamlFormat()}
_T = TypeVar("_T")

_WRITERS: dict[str, Writer] = {
    ".yaml": YamlFormat(),
    ".yml": YamlFormat(),
    ".html": HtmlWriter(),
    ".htm": HtmlWriter(),
}


def _pick(table: dict[str, _T], path: Path, action: str) -> _T:
    try:
        return table[path.suffix.lower()]
    except KeyError:
        known = ", ".join(sorted(table))
        msg = f"cannot {action} {path.name!r}: supported extensions are {known}"
        raise UnsupportedFormatError(msg) from None


def read_file(path: Path) -> BookmarkFile:
    """Read and validate a bookmark file, choosing the format by extension."""
    reader = _pick(_READERS, path, "read")
    return reader.read(path.read_text(encoding="utf-8"))


def write_file(model: BookmarkFile, path: Path) -> None:
    """Write a bookmark file, choosing the format by extension."""
    writer = _pick(_WRITERS, path, "write")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(writer.write(model), encoding="utf-8", newline="\n")
