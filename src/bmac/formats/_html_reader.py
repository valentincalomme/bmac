"""Netscape Bookmark HTML to the model, as exported by Chrome, Firefox, Safari and Edge.

The format has no formal spec and leaves most tags unclosed (``<DT>``, ``<DD>``, ``<p>``),
so a tree-building parser would have to guess. Instead this reader listens to the
standard library's event parser and keeps an explicit stack of open folders:

* ``<H3>`` announces a folder; the next ``<DL>`` opens it and ``</DL>`` closes it.
* ``<A>`` is a bookmark; ``<HR>`` is a separator.
* ``<DD>`` holds a description for the item just before it, up to the next tag.

The reader is lenient about structure and strict only about what the model requires.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from html.parser import HTMLParser
from typing import Any

import pydantic

from bmac.errors import FormatError, Issue, OnSkip, ValidationError
from bmac.model import (
    RESERVED_ATTRS,
    Bookmark,
    BookmarkFile,
    Folder,
    Item,
    Separator,
    is_attribute_name,
)

_Attrs = dict[str, str]


def _parse_date(raw: str | None) -> datetime | None:
    """Read a Unix timestamp. Values too large for seconds are taken as smaller units."""
    # Browsers disagree on the unit: some write milliseconds or microseconds.
    if not raw or not raw.strip().lstrip("-").isdigit():
        return None
    value = int(raw)
    if value == 0:
        return None
    for scale in (1, 1_000, 1_000_000):
        try:
            return datetime.fromtimestamp(value / scale, tz=UTC)
        except (OverflowError, OSError, ValueError):
            continue
    return None


def _split_tags(raw: str | None) -> tuple[str, ...]:
    return tuple(tag.strip() for tag in (raw or "").split(",") if tag.strip())


@dataclass
class _Draft:
    """A bookmark or folder being read; turned into a model once the document ends."""

    kind: str
    attrs: _Attrs
    title: str = ""
    description: str | None = None
    items: list[_Draft | Separator] = field(default_factory=list)

    def build(self, path: str, report: OnSkip) -> Item:
        # A damaged attribute is no reason to refuse the bookmark that it is on
        attrs = {name: value for name, value in self.attrs.items() if is_attribute_name(name)}
        common: dict[str, Any] = {
            "title": self.title,
            "description": self.description,
            "add_date": _parse_date(attrs.pop("ADD_DATE", None)),
            "last_modified": _parse_date(attrs.pop("LAST_MODIFIED", None)),
        }
        if self.kind == "folder":
            toolbar = attrs.pop("PERSONAL_TOOLBAR_FOLDER", "").lower() == "true"
            children = _build_all(self.items, f"{path}.items", report)
            # An attribute that only fits a bookmark is no reason to lose a whole folder
            rest = {name: value for name, value in attrs.items() if name not in RESERVED_ATTRS}
            return Folder(**common, items=children, toolbar=toolbar, attrs=rest)
        return Bookmark(
            **common,
            url=attrs.pop("HREF", ""),
            icon=attrs.pop("ICON", None),
            tags=_split_tags(attrs.pop("TAGS", None)),
            attrs=attrs,
        )


def _build_all(items: Iterable[_Draft | Separator], path: str, report: OnSkip) -> tuple[Item, ...]:
    """Turn drafts into models. Leaves out the invalid ones, and reports each with its path."""
    built: list[Item] = []
    for index, item in enumerate(items):
        here = f"{path}[{index}]"
        try:
            built.append(item if isinstance(item, Separator) else item.build(here, report))
        except pydantic.ValidationError as exc:
            for err in exc.errors():
                where = ".".join([here, *(str(part) for part in err["loc"])])
                report(Issue(where, err["msg"].removeprefix("Value error, ")))
    return tuple(built)


class _Parser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title: str | None = None
        self.root = _Draft("folder", {})
        self.stack: list[_Draft] = [self.root]
        self.opened_root = False
        self.announced: _Draft | None = None  # folder whose <H3> was read, awaiting <DL>
        self.last: _Draft | None = None  # item a following <DD> describes
        self.capture: list[str] | None = None
        self.capture_tag = ""

    @property
    def current(self) -> _Draft:
        return self.stack[-1]

    def _start_capture(self, tag: str) -> None:
        self.capture, self.capture_tag = [], tag

    def _end_capture(self) -> str:
        text = "".join(self.capture or [])
        self.capture, self.capture_tag = None, ""
        return text

    def _end_description(self) -> None:
        if self.capture_tag == "dd":
            text = self._end_capture()
            if self.last is not None:
                self.last.description = text.strip() or None

    def handle_starttag(self, tag: str, attrs: Iterable[tuple[str, str | None]]) -> None:
        self._end_description()
        upper = {name.upper(): value or "" for name, value in attrs}
        if tag == "h1":
            self._start_capture("h1")
        elif tag == "h3":
            folder = _Draft("folder", upper)
            self.current.items.append(folder)
            self.announced = self.last = folder
            self._start_capture("h3")
        elif tag == "a":
            bookmark = _Draft("bookmark", upper)
            self.current.items.append(bookmark)
            self.announced, self.last = None, bookmark
            self._start_capture("a")
        elif tag == "dd":
            self._start_capture("dd")
        elif tag == "hr":
            self.current.items.append(Separator())
            self.announced = self.last = None
        elif tag == "dl":
            self._open_list()

    def _open_list(self) -> None:
        if self.announced is not None:
            self.stack.append(self.announced)
        elif not self.opened_root:
            self.opened_root = True
        # A <DL> with no folder before it is treated as part of the current folder.
        self.announced = self.last = None

    def handle_startendtag(self, tag: str, attrs: Iterable[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag: str) -> None:
        if tag == "dl":
            self._end_description()
            if len(self.stack) > 1:
                self.stack.pop()
            self.announced = self.last = None
        elif tag == self.capture_tag and tag in {"h1", "h3", "a"}:
            text = self._end_capture()
            if tag == "h1":
                self.title = text
            elif self.last is not None:
                self.last.title = text

    def handle_data(self, data: str) -> None:
        if self.capture is not None:
            self.capture.append(data)


@dataclass(frozen=True, slots=True)
class HtmlReader:
    """Reads Netscape Bookmark HTML exported by a browser.

    ``on_skip`` gets the problem of each invalid bookmark, which is then left out. Without
    it, invalid bookmarks raise one ``ValidationError`` that lists them all.
    """

    on_skip: OnSkip | None = None

    def read(self, text: str) -> BookmarkFile:
        parser = _Parser()
        try:
            parser.feed(text)
            parser.close()
        except AssertionError as exc:
            # Python versions before the fixes of 2025 raise this for some malformed input
            msg = f"invalid bookmark HTML: {exc}"
            raise FormatError(msg) from None
        if not parser.opened_root:
            msg = "no bookmark list (<DL>) found; is this a bookmark export?"
            raise FormatError(msg)
        problems: list[Issue] = []
        items = _build_all(parser.root.items, "items", self.on_skip or problems.append)
        if problems:
            raise ValidationError(problems)
        title = "Bookmarks" if parser.title is None else parser.title
        return BookmarkFile(title=title, items=items)
