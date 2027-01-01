"""Choosing a format by file extension, and reading or writing files with it."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from bmac._includes import TreeLoader, read_with_includes
from bmac._places import Places
from bmac.errors import FormatError, OnSkip, UnsupportedFormatError
from bmac.formats import Reader, Writer
from bmac.formats._chrome_json import ChromeJsonReader
from bmac.formats._html_reader import HtmlReader
from bmac.formats._html_writer import HtmlWriter
from bmac.formats._json import JsonFormat
from bmac.formats._toml import TomlFormat
from bmac.formats._yaml import YamlFormat
from bmac.model import BookmarkFile

_YAML = frozenset({".yaml", ".yml"})
_JSON = frozenset({".json"})
_TOML = frozenset({".toml"})
_HTML = frozenset({".html", ".htm"})
_KNOWN = ", ".join(sorted(_YAML | _JSON | _TOML | _HTML))


def _suffix(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix not in _YAML | _JSON | _TOML | _HTML:
        msg = f"unsupported file {path.name!r}: supported extensions are {_KNOWN}"
        raise UnsupportedFormatError(msg)
    return suffix


INPUT_FORMATS = ("yaml", "toml", "json", "html", "chrome-json")
"""Names accepted by ``reader_for(..., fmt=...)`` and ``bmac convert --from``."""


def _named_reader(fmt: str) -> Reader:
    readers: dict[str, Reader] = {
        "yaml": YamlFormat(),
        "toml": TomlFormat(),
        "json": JsonFormat(),
        "html": HtmlReader(),
        "chrome-json": ChromeJsonReader(),
    }
    if fmt not in readers:
        msg = f"unknown input format {fmt!r}: choose one of {', '.join(INPUT_FORMATS)}"
        raise UnsupportedFormatError(msg)
    return readers[fmt]


def reader_for(path: Path, fmt: str | None = None) -> Reader:
    """The reader for a file: the named format ``fmt``, or else the one its extension selects."""
    if fmt is not None:
        return _named_reader(fmt)
    suffix = _suffix(path)
    if suffix in _HTML:
        return HtmlReader()
    if suffix in _TOML:
        return TomlFormat()
    return JsonFormat() if suffix in _JSON else YamlFormat()


def writer_for(path: Path, *, icons: bool = True, dates: bool = True) -> Writer:
    """The writer for a file, chosen by its extension.

    ``icons`` and ``dates`` apply to text formats; HTML always writes what the model holds.
    """
    suffix = _suffix(path)
    if suffix in _HTML:
        return HtmlWriter()
    if suffix in _JSON:
        return JsonFormat(icons=icons, dates=dates)
    if suffix in _TOML:
        return TomlFormat(icons=icons, dates=dates)
    return YamlFormat(icons=icons, dates=dates)


def read_text(path: Path) -> str:
    """The text of a file, or a ``FormatError`` if it isn't UTF-8."""
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        msg = f"the file is not UTF-8 text: {exc.reason} at byte {exc.start}"
        raise FormatError(msg) from None


def _tree_loader(path: Path, fmt: str | None = None) -> TreeLoader | None:
    """The loader for a text format that can include and be included, if ``path`` is one."""
    try:
        reader = reader_for(path, fmt)
    except UnsupportedFormatError:
        return None
    return reader if isinstance(reader, YamlFormat | JsonFormat | TomlFormat) else None


def read_file(path: Path, fmt: str | None = None, *, on_skip: OnSkip | None = None) -> BookmarkFile:
    """Read and validate a bookmark file, in format ``fmt`` or else chosen by extension.

    The formats are ``yaml``, ``toml``, ``json``, ``html`` and ``chrome-json``. The last one is
    Chrome's own ``Bookmarks`` file, which has no extension. Text formats may ``include`` other
    files, whose format always follows their extension.

    With ``on_skip``, invalid bookmarks in a browser export are left out instead of raising a
    ``ValidationError``, and ``on_skip`` gets the ``Issue`` of each. Other formats don't
    support that, because there the author can correct the file.
    """
    model, _ = read_with_places(path, fmt, on_skip=on_skip)
    return model


def read_with_places(
    path: Path, fmt: str | None = None, *, on_skip: OnSkip | None = None
) -> tuple[BookmarkFile, Places]:
    """Do what ``read_file`` does, and also say where each entry is written."""
    reader = reader_for(path, fmt)
    if on_skip is not None:
        if not isinstance(reader, HtmlReader | ChromeJsonReader):
            msg = f"only a browser export can skip invalid bookmarks; correct {path.name} instead"
            raise UnsupportedFormatError(msg)
        reader = replace(reader, on_skip=on_skip)
    loader = _tree_loader(path, fmt)
    if loader is not None:
        return read_with_includes(path, loader, _tree_loader, read_text)
    return reader.read(read_text(path)), {}


def write_file(model: BookmarkFile, path: Path, *, icons: bool = True, dates: bool = True) -> None:
    """Write a bookmark file, choosing the format by extension."""
    text = writer_for(path, icons=icons, dates=dates).write(model)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
