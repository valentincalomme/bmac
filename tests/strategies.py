"""Hypothesis strategies that generate arbitrary valid models."""

from __future__ import annotations

from datetime import UTC, datetime

from hypothesis import strategies as st

from bmac import Bookmark, BookmarkFile, Folder, Item, Rules, Separator
from bmac.model import RESERVED_ATTRS

text = st.text(st.characters(codec="utf-8", exclude_categories=("Cs", "Cc")), max_size=20)
# Hypothesis wants limits without a time zone, and adds the zone itself.
dates = st.none() | st.datetimes(
    min_value=datetime(1990, 1, 1, tzinfo=UTC).replace(tzinfo=None),
    max_value=datetime(2100, 1, 1, tzinfo=UTC).replace(tzinfo=None),
    timezones=st.just(UTC),
).map(lambda d: d.replace(microsecond=0))
urls = st.builds(
    "{}://{}.example/{}".format,
    st.sampled_from(["http", "https", "ftp", "file"]),
    st.from_regex(r"[a-z]{1,10}", fullmatch=True),
    st.from_regex(r"[a-z0-9/?=&]{0,10}", fullmatch=True),
)
attrs = st.dictionaries(
    st.from_regex(r"[A-Z_]{1,8}", fullmatch=True).filter(lambda k: k not in RESERVED_ATTRS),
    text,
    max_size=2,
)
tags = st.lists(st.from_regex(r"[a-z0-9-]{1,10}", fullmatch=True), max_size=3).map(tuple)

bookmarks = st.builds(
    Bookmark,
    title=text,
    url=urls,
    add_date=dates,
    last_modified=dates,
    icon=st.none() | st.just("data:image/png;base64,AA=="),
    tags=tags,
    description=st.none() | text,
    attrs=attrs,
)


def _folders(children: st.SearchStrategy[Item]) -> st.SearchStrategy[Item]:
    return st.builds(
        Folder,
        title=text,
        items=st.lists(children, max_size=4).map(tuple),
        toolbar=st.booleans(),
        description=st.none() | text,
        add_date=dates,
        last_modified=dates,
        attrs=attrs,
    )


items: st.SearchStrategy[Item] = st.recursive(
    bookmarks | st.just(Separator()), _folders, max_leaves=12
)

browser_files = st.builds(BookmarkFile, title=text, items=st.lists(items, max_size=5).map(tuple))
"""Models with only what HTML can carry: no build settings or rules."""

files = st.builds(
    BookmarkFile,
    title=text,
    items=st.lists(items, max_size=5).map(tuple),
    output=st.none() | st.just("out/bookmarks.html"),
    root=st.none() | text,
    rules=st.builds(
        Rules,
        duplicates=st.sampled_from(["error", "warning", "allow"]),
        duplicates_ignore=st.sampled_from([(), ("http",), ("www", "trailing_slash", "tracking")]),
        schemes=st.none()
        | st.lists(st.from_regex(r"[a-z]{2,6}", fullmatch=True), min_size=1, max_size=2).map(tuple),
        allow_urls=st.sampled_from([(), ("*",)]),
        block_urls=st.sampled_from([(), ("blocked.test", "*/private")]),
        require=st.sampled_from([(), ("description",), ("tags", "description")]),
    ),
)
