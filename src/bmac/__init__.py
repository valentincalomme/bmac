"""bmac: bookmarks as code.

Author bookmarks in YAML, validate them, and build one Netscape HTML file that any
browser can import.
"""

from __future__ import annotations

from bmac._files import read_file, write_file
from bmac._transform import wrap_in_folder
from bmac.checks import check
from bmac.errors import (
    BmacError,
    FormatError,
    Issue,
    Severity,
    UnsupportedFormatError,
    ValidationError,
)
from bmac.formats._html_writer import HtmlWriter
from bmac.formats._yaml import YamlFormat
from bmac.model import Bookmark, BookmarkFile, Folder, Item, Separator

__all__ = [
    "BmacError",
    "Bookmark",
    "BookmarkFile",
    "Folder",
    "FormatError",
    "HtmlWriter",
    "Issue",
    "Item",
    "Separator",
    "Severity",
    "UnsupportedFormatError",
    "ValidationError",
    "YamlFormat",
    "check",
    "read_file",
    "wrap_in_folder",
    "write_file",
]
