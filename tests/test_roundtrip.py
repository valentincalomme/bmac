"""Property test: any valid model survives a trip through YAML."""

from __future__ import annotations

from datetime import UTC, datetime

from hypothesis import given
from hypothesis import strategies as st

from bmac import Bookmark, BookmarkFile, Folder, Item, Separator, YamlFormat

_text = st.text(st.characters(codec="utf-8", exclude_categories=("Cs", "Cc")), max_size=20)
_dates = st.none() | st.datetimes(
    min_value=datetime(1990, 1, 1), max_value=datetime(2100, 1, 1), timezones=st.just(UTC)
).map(lambda d: d.replace(microsecond=0))
_urls = st.builds(
    "{}://{}.example/{}".format,
    st.sampled_from(["http", "https", "ftp", "file"]),
    st.from_regex(r"[a-z]{1,10}", fullmatch=True),
    st.from_regex(r"[a-z0-9/]{0,10}", fullmatch=True),
)
_attrs = st.dictionaries(st.from_regex(r"[A-Z_]{1,8}", fullmatch=True), _text, max_size=2)

_bookmarks = st.builds(
    Bookmark,
    title=_text,
    url=_urls,
    add_date=_dates,
    last_modified=_dates,
    icon=st.none() | st.just("data:image/png;base64,AA=="),
    tags=st.lists(_text, max_size=3).map(tuple),
    description=st.none() | _text,
    attrs=_attrs,
)


def _folders(children: st.SearchStrategy[Item]) -> st.SearchStrategy[Item]:
    return st.builds(
        Folder,
        title=_text,
        items=st.lists(children, max_size=4).map(tuple),
        toolbar=st.booleans(),
        description=st.none() | _text,
        add_date=_dates,
        attrs=_attrs,
    )


_items: st.SearchStrategy[Item] = st.recursive(
    _bookmarks | st.just(Separator()), _folders, max_leaves=12
)
_files = st.builds(
    BookmarkFile,
    title=_text,
    items=st.lists(_items, max_size=5).map(tuple),
    allow_schemes=st.lists(st.from_regex(r"[a-z]{2,6}", fullmatch=True), max_size=2).map(tuple),
    allow_duplicates=st.booleans(),
)


@given(_files)
def test_yaml_round_trip(model: BookmarkFile) -> None:
    fmt = YamlFormat()
    assert fmt.read(fmt.write(model)) == model
