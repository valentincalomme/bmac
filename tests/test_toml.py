"""TOML authoring: same shape as YAML, stdlib reader, optional writer."""

from __future__ import annotations

import builtins
from datetime import UTC, datetime
from typing import Any

import pytest

from bmac import (
    Bookmark,
    Folder,
    FormatError,
    Separator,
    TomlFormat,
    UnsupportedFormatError,
    YamlFormat,
)

AUTHORED = """
title = "Team"
output = "site/bookmarks.html"

[[items]]
title = "Python"
toolbar = true
items = [
  { Pydantic = "https://docs.pydantic.dev" },
  { title = "Ruff", url = "https://docs.astral.sh/ruff", tags = ["lint"] },
  "---",
]

[[items]]
title = "Dated"
url = "https://dated.example"
add_date = 2024-01-02T03:04:05Z
"""


def test_reads_the_authoring_shape() -> None:
    model = TomlFormat().read(AUTHORED)
    assert model.title == "Team"
    assert model.output == "site/bookmarks.html"
    assert model.items == (
        Folder(
            title="Python",
            toolbar=True,
            items=(
                Bookmark(title="Pydantic", url="https://docs.pydantic.dev"),
                Bookmark(title="Ruff", url="https://docs.astral.sh/ruff", tags=("lint",)),
                Separator(),
            ),
        ),
        Bookmark(
            title="Dated",
            url="https://dated.example",
            add_date=datetime(2024, 1, 2, 3, 4, 5, tzinfo=UTC),
        ),
    )


def test_same_model_as_the_yaml_equivalent() -> None:
    yaml_text = YamlFormat().write(TomlFormat().read(AUTHORED))
    assert YamlFormat().read(yaml_text) == TomlFormat().read(AUTHORED)


def test_malformed_toml_is_a_format_error() -> None:
    with pytest.raises(FormatError):
        TomlFormat().read("title = [unclosed")


def test_writing_without_the_extra_says_how_to_install(monkeypatch: pytest.MonkeyPatch) -> None:
    real_import = builtins.__import__

    def fake_import(name: str, *args: Any, **kwargs: Any) -> Any:
        if name == "tomli_w":
            raise ImportError(name)
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake_import)
    model = TomlFormat().read(AUTHORED)
    with pytest.raises(UnsupportedFormatError, match=r"bmac\[toml\]"):
        TomlFormat().write(model)
