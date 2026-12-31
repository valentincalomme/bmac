"""The data model: the contract every format reads into and writes from.

This module imports nothing from the rest of the package.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from datetime import UTC, datetime
from typing import Annotated, Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator


class _Node(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


_SCHEME = re.compile(r"[a-z][a-z0-9+.-]*")

RESERVED_ATTRS = frozenset(
    {"HREF", "ADD_DATE", "LAST_MODIFIED", "ICON", "TAGS", "PERSONAL_TOOLBAR_FOLDER"}
)
"""HTML attributes the model stores in its own fields, so ``attrs`` cannot hold them."""

_ATTRIBUTE_NAME = re.compile(r"""[^\s"'<>/=\x00-\x1f\x7f]+""")


def is_attribute_name(name: str) -> bool:
    """Whether HTML allows the name. Values are escaped, but a name can only be refused."""
    return _ATTRIBUTE_NAME.fullmatch(name) is not None


def _attrs(value: Mapping[str, str]) -> dict[str, str]:
    """Upper-case attribute names, as HTML is case-insensitive, and refuse unusable ones."""
    if odd := [name for name in value if not is_attribute_name(name)]:
        msg = f"attrs cannot use {odd[0]!r} as a name: no spaces, quotes, <, >, / or ="
        raise ValueError(msg)
    result = {name.upper(): text for name, text in value.items()}
    if len(result) != len(value):
        msg = "attrs has two names that differ only in case"
        raise ValueError(msg)
    if clash := sorted(RESERVED_ATTRS & set(result)):
        msg = f"attrs cannot set {', '.join(clash)}; use the matching field instead"
        raise ValueError(msg)
    return result


def _description(value: str | None) -> str | None:
    """Trim descriptions, and treat a blank one as absent."""
    if value is None:
        return None
    return value.strip() or None


def _aware(value: datetime | None) -> datetime | None:
    """Treat naive datetimes as UTC so that output never depends on the local zone."""
    if value is None or value.tzinfo is not None:
        return value
    return value.replace(tzinfo=UTC)


class Bookmark(_Node):
    """A single link."""

    type: Literal["bookmark"] = "bookmark"
    title: str
    url: str
    add_date: datetime | None = None
    last_modified: datetime | None = None
    icon: str | None = None
    tags: tuple[str, ...] = ()
    description: str | None = None
    attrs: dict[str, str] = Field(default_factory=dict)

    @field_validator("url")
    @classmethod
    def _url_has_scheme(cls, value: str) -> str:
        value = value.strip()
        if not urlsplit(value).scheme:
            msg = f"URL {value!r} has no scheme, for example https://"
            raise ValueError(msg)
        return value

    @field_validator("add_date", "last_modified")
    @classmethod
    def _dates_are_aware(cls, value: datetime | None) -> datetime | None:
        return _aware(value)

    @field_validator("tags")
    @classmethod
    def _tags_are_words(cls, value: Iterable[str]) -> tuple[str, ...]:
        tags = tuple(tag.strip() for tag in value)
        if any(not tag or "," in tag for tag in tags):
            msg = "tags must be non-empty and cannot contain commas"
            raise ValueError(msg)
        return tags

    @field_validator("description")
    @classmethod
    def _trim_description(cls, value: str | None) -> str | None:
        return _description(value)

    @field_validator("attrs")
    @classmethod
    def _check_attrs(cls, value: Mapping[str, str]) -> dict[str, str]:
        return _attrs(value)


class Separator(_Node):
    """A horizontal rule between items, ``<HR>`` in HTML."""

    type: Literal["separator"] = "separator"


class Rules(_Node):
    """What a collection, or one folder of it, may contain.

    ``duplicates`` says what to do with a URL that appears twice, and ``duplicates_ignore``
    which differences between two URLs don't count. ``schemes`` holds every accepted URL scheme.
    ``None`` stands for the usual ones, plus ``javascript`` with a warning. ``allow_urls`` and
    ``block_urls`` hold patterns such as ``example.org/docs``. A URL has to match one of the
    first, if there are any, and none of the second. ``require`` names what every bookmark needs
    besides a title and a URL.

    In a folder, a rule that isn't set has the value of the folder around it, or of the file.
    """

    duplicates: Literal["error", "warning", "allow"] = "error"
    duplicates_ignore: tuple[
        Literal["http", "www", "trailing_slash", "fragment", "tracking"], ...
    ] = ()
    schemes: tuple[str, ...] | None = None
    allow_urls: tuple[str, ...] = ()
    block_urls: tuple[str, ...] = ()
    require: tuple[Literal["description", "tags"], ...] = ()

    @field_validator("schemes")
    @classmethod
    def _schemes_are_names(cls, value: Iterable[str] | None) -> tuple[str, ...] | None:
        if value is None:
            return None
        schemes = tuple(scheme.lower() for scheme in value)
        if not schemes:
            msg = "name at least one scheme, or no URL is accepted"
            raise ValueError(msg)
        if odd := [scheme for scheme in schemes if not _SCHEME.fullmatch(scheme)]:
            msg = f"{odd[0]!r} is not a scheme; write only the part before the colon, such as https"
            raise ValueError(msg)
        return schemes


class Folder(_Node):
    """A named, ordered group of items."""

    type: Literal["folder"] = "folder"
    title: str
    items: tuple[Item, ...] = ()
    toolbar: bool = False
    rules: Rules = Rules()
    description: str | None = None
    add_date: datetime | None = None
    last_modified: datetime | None = None
    attrs: dict[str, str] = Field(default_factory=dict)

    @field_validator("add_date", "last_modified")
    @classmethod
    def _dates_are_aware(cls, value: datetime | None) -> datetime | None:
        return _aware(value)

    @field_validator("description")
    @classmethod
    def _trim_description(cls, value: str | None) -> str | None:
        return _description(value)

    @field_validator("attrs")
    @classmethod
    def _check_attrs(cls, value: Mapping[str, str]) -> dict[str, str]:
        return _attrs(value)


Item = Annotated[Bookmark | Folder | Separator, Field(discriminator="type")]
"""Anything that can sit inside a folder."""


class BookmarkFile(_Node):
    """The root of a bookmark collection, plus the build settings and validation rules.

    ``output`` is where ``bmac build`` writes, relative to the source file. ``root`` names
    a folder that wraps every item in the built file. Neither is part of the bookmarks
    themselves, and the HTML writer ignores both.
    """

    title: str = "Bookmarks"
    items: tuple[Item, ...] = ()
    output: str | None = None
    root: str | None = None
    rules: Rules = Rules()


Folder.model_rebuild()
BookmarkFile.model_rebuild()
