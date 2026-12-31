"""The flat layout builds the same model as the nested one."""

from __future__ import annotations

import pytest

from bmac import TomlFormat, ValidationError, YamlFormat
from tests.conftest import Load

NESTED = """
title: Team
items:
  - title: Python
    toolbar: true
    items:
      - Ruff: https://docs.astral.sh/ruff
      - title: Tooling
        items:
          - uv: https://docs.astral.sh/uv
      - {title: Pydantic, url: "https://docs.pydantic.dev", tags: [validation]}
  - PyPI: https://pypi.org
"""

FLAT = """
title: Team
toolbar_folder: Python
bookmarks:
  - {title: Ruff, url: "https://docs.astral.sh/ruff", folder: Python}
  - {title: uv, url: "https://docs.astral.sh/uv", folder: Python/Tooling}
  - {title: Pydantic, url: "https://docs.pydantic.dev", folder: Python, tags: [validation]}
  - PyPI: https://pypi.org
"""


def test_flat_equals_nested(load: Load) -> None:
    assert load(FLAT) == load(NESTED)


def test_flat_toml() -> None:
    toml = """
title = "Team"
toolbar_folder = "Python"

[[bookmarks]]
title = "Ruff"
url = "https://docs.astral.sh/ruff"
folder = "Python"

[[bookmarks]]
title = "uv"
url = "https://docs.astral.sh/uv"
folder = "Python/Tooling"

[[bookmarks]]
title = "Pydantic"
url = "https://docs.pydantic.dev"
folder = "Python"
tags = ["validation"]

[[bookmarks]]
PyPI = "https://pypi.org"
"""
    assert TomlFormat().read(toml) == YamlFormat().read(NESTED)


def test_spaces_around_path_parts_are_ignored(load: Load) -> None:
    a = load("bookmarks:\n  - {title: A, url: 'https://a.example', folder: ' X / Y '}\n")
    b = load("bookmarks:\n  - {title: A, url: 'https://a.example', folder: X/Y}\n")
    assert a == b


@pytest.mark.parametrize(
    ("source", "path", "message"),
    [
        ("items: []\nbookmarks: []\n", "bookmarks", "not both"),
        ("bookmarks: nope\n", "bookmarks", "must be a list"),
        (
            "bookmarks:\n  - {title: A, url: 'https://a', folder: 'X//Y'}\n",
            "bookmarks[0].folder",
            "empty part",
        ),
        (
            "bookmarks:\n  - {title: A, url: 'https://a', folder: 3}\n",
            "bookmarks[0].folder",
            "must be a path",
        ),
        ("bookmarks:\n  - {title: A, url: no-scheme}\n", "bookmarks[0].url", "no scheme"),
        (
            "bookmarks:\n  - {title: A, url: 'https://a', colour: red}\n",
            "bookmarks[0].colour",
            "Extra inputs",
        ),
        ("bookmarks:\n  - ---\n", "bookmarks[0]", "expected a bookmark"),
        ("bookmarks:\n  - {title: F, items: []}\n", "bookmarks[0]", "expected a bookmark"),
        (
            "toolbar_folder: Nope\nbookmarks:\n  - A: https://a.example\n",
            "toolbar_folder",
            "no top-level folder",
        ),
        ("bookmarks: []\ncolour: red\n", "colour", "Extra inputs"),
    ],
)
def test_errors_point_at_the_flat_path(load: Load, source: str, path: str, message: str) -> None:
    with pytest.raises(ValidationError) as caught:
        load(source)
    assert caught.value.issues[0].path == path
    assert message in caught.value.issues[0].message


def test_every_bookmark_error_is_reported(load: Load) -> None:
    with pytest.raises(ValidationError) as caught:
        load("bookmarks:\n  - {title: A, url: x}\n  - {title: B, url: y}\n")
    assert [i.path for i in caught.value.issues] == ["bookmarks[0].url", "bookmarks[1].url"]


def test_a_blank_folder_is_the_top_level(load: Load) -> None:
    model = load("bookmarks:\n  - {title: A, url: 'https://a.example', folder: ' '}\n")
    assert model == load("items:\n  - A: https://a.example\n")


def test_the_toolbar_folder_is_a_title(load: Load) -> None:
    with pytest.raises(ValidationError, match="must be a folder title"):
        load("toolbar_folder: [Python]\nbookmarks:\n  - A: https://a.example\n")
