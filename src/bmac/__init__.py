"""bmac: bookmarks as code.

Author bookmarks in YAML, validate them, and build one Netscape HTML file that any
browser can import. Existing browser exports can be converted back into YAML.
"""

from __future__ import annotations

from bmac._diff import Change, ChangeKind, diff
from bmac._files import read_file, reader_for, write_file, writer_for
from bmac._format import format_yaml
from bmac._transform import wrap_in_folder
from bmac.checks import MissingToolError, check, check_links
from bmac.errors import (
    BmacError,
    FormatError,
    Issue,
    Severity,
    UnsupportedFormatError,
    ValidationError,
)
from bmac.formats._html_reader import HtmlReader
from bmac.formats._html_writer import HtmlWriter
from bmac.formats._json import JsonFormat
from bmac.formats._toml import TomlFormat
from bmac.formats._yaml import YamlFormat
from bmac.model import Bookmark, BookmarkFile, Folder, Item, Rules, Separator

__all__ = [
    "BmacError",
    "Bookmark",
    "BookmarkFile",
    "Change",
    "ChangeKind",
    "Folder",
    "FormatError",
    "HtmlReader",
    "HtmlWriter",
    "Issue",
    "Item",
    "JsonFormat",
    "MissingToolError",
    "Rules",
    "Separator",
    "Severity",
    "TomlFormat",
    "UnsupportedFormatError",
    "ValidationError",
    "YamlFormat",
    "check",
    "check_links",
    "diff",
    "format_yaml",
    "read_file",
    "reader_for",
    "wrap_in_folder",
    "write_file",
    "writer_for",
]
