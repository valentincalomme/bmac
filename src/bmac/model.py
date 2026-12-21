"""The data model: the contract every format reads into and writes from.

This module imports nothing from the rest of the package.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Annotated, Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator


class _Node(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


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


class Separator(_Node):
    """A horizontal rule between items, ``<HR>`` in HTML."""

    type: Literal["separator"] = "separator"


class Folder(_Node):
    """A named, ordered group of items."""

    type: Literal["folder"] = "folder"
    title: str
    items: tuple[Item, ...] = ()
    toolbar: bool = False
    description: str | None = None
    add_date: datetime | None = None
    last_modified: datetime | None = None
    attrs: dict[str, str] = Field(default_factory=dict)

    @field_validator("add_date", "last_modified")
    @classmethod
    def _dates_are_aware(cls, value: datetime | None) -> datetime | None:
        return _aware(value)


Item = Annotated[Bookmark | Folder | Separator, Field(discriminator="type")]
"""Anything that can sit inside a folder."""


class BookmarkFile(_Node):
    """The root of a bookmark collection, plus the build settings and validation policy.

    ``output`` is where ``bmac build`` writes, relative to the source file. ``root`` names
    a folder that wraps every item in the built file. Neither is part of the bookmarks
    themselves, and the HTML writer ignores both.
    """

    title: str = "Bookmarks"
    items: tuple[Item, ...] = ()
    output: str | None = None
    root: str | None = None
    allow_schemes: tuple[str, ...] = ()
    allow_duplicates: bool = False


Folder.model_rebuild()
BookmarkFile.model_rebuild()
