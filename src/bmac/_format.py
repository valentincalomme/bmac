"""Rewriting YAML in one fixed layout, with its comments.

PyYAML, which reads the bookmarks, drops comments. So this uses ``ruamel.yaml``, an optional
package that is installed with ``pip install 'bmac[fmt]'``.
"""

from __future__ import annotations

from io import StringIO
from pathlib import Path
from typing import TYPE_CHECKING

from bmac._urls import normalize_url
from bmac.errors import FormatError, UnsupportedFormatError
from bmac.formats._authored import SEPARATOR, is_shorthand
from bmac.formats._yaml import WIDTH, YamlFormat

if TYPE_CHECKING:
    from ruamel.yaml import YAML


def _load(text: str) -> tuple[YAML, object]:
    """The parsed text with its comments, and what can write it again."""
    try:
        # An optional dependency, so everything except formatting has to work without it
        # ruff: ignore[import-outside-top-level]
        import ruamel.yaml.error
    except ImportError:
        msg = "formatting needs the fmt extra: pip install 'bmac[fmt]'"
        raise UnsupportedFormatError(msg) from None
    yaml = ruamel.yaml.YAML()
    # It follows YAML 1.2, where "yes" is text without quotes. PyYAML would read true.
    yaml.preserve_quotes = True
    yaml.width = WIDTH
    yaml.indent(mapping=2, sequence=4, offset=2)
    try:
        return yaml, yaml.load(text)
    except ruamel.yaml.error.MarkedYAMLError as exc:
        # It refuses a little more than PyYAML does, such as a key that is there twice
        msg = f"can't format this file: {exc.problem}"
        raise FormatError(msg) from exc


def _replace_separators(node: object, name: str) -> None:
    """Give every separator another name for a moment, or it would be written with quotes."""
    if isinstance(node, dict):
        for value in node.values():
            _replace_separators(value, name)
    elif isinstance(node, list):
        for index, value in enumerate(node):
            if value == SEPARATOR:
                node[index] = name
            _replace_separators(value, name)


def _normalize_urls(entries: object) -> None:
    """Rewrite the URL of each bookmark in a list, and in the folders in it."""
    if not isinstance(entries, list):
        return
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        _normalize_urls(entry.get("items"))
        key = next(iter(entry)) if is_shorthand(entry) else "url"
        url = entry.get(key)
        if isinstance(url, str) and (normal := normalize_url(url)) != url:
            # The type of the text holds its quotes
            entry[key] = type(url)(normal)


def format_yaml(text: str, *, urls: bool = False) -> str:
    """Rewrite YAML with the same indentation and spacing everywhere, and keep the comments.

    With ``urls``, also write each URL as a browser would, such as ``https://example.org/`` for
    ``https://Example.org:443``.

    Needs ``bmac[fmt]``. Raises ``FormatError`` if the text isn't YAML, or if the result would
    mean something else.
    """
    before = YamlFormat().load(text)
    if not isinstance(before, dict | list):
        return text
    yaml, data = _load(text)
    name = "separator"
    while name in text:
        name += "_"
    if urls:
        for content in (before, data):
            if isinstance(content, dict):
                _normalize_urls(content.get("items"))
                _normalize_urls(content.get("bookmarks"))
    _replace_separators(data, name)
    stream = StringIO()
    yaml.dump(data, stream)
    result = stream.getvalue().replace(name, SEPARATOR)
    # This replaces what someone wrote by hand, so rather stop than lose a part of it
    if YamlFormat().load(result) != before:
        msg = "formatting would change what this file means, so it is left as it is"
        raise FormatError(msg)
    return result


def is_yaml(path: Path) -> bool:
    """Whether ``format_yaml`` is for this file."""
    return path.suffix.lower() in {".yaml", ".yml"}
