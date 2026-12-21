"""Property tests: any valid model survives a trip through every format."""

from __future__ import annotations

from hypothesis import given

from bmac import BookmarkFile, HtmlReader, HtmlWriter, JsonFormat, TomlFormat, YamlFormat
from tests.strategies import browser_files, files


@given(files)
def test_yaml_round_trip(model: BookmarkFile) -> None:
    fmt = YamlFormat()
    assert fmt.read(fmt.write(model)) == model


@given(files)
def test_json_round_trip(model: BookmarkFile) -> None:
    fmt = JsonFormat()
    assert fmt.read(fmt.write(model)) == model


@given(files)
def test_toml_round_trip(model: BookmarkFile) -> None:
    fmt = TomlFormat()
    assert fmt.read(fmt.write(model)) == model


@given(browser_files)
def test_html_round_trip(model: BookmarkFile) -> None:
    assert HtmlReader().read(HtmlWriter().write(model)) == model


@given(browser_files)
def test_html_through_yaml_builds_the_same_file(model: BookmarkFile) -> None:
    html = HtmlWriter().write(model)
    yaml_text = YamlFormat().write(HtmlReader().read(html))
    assert HtmlWriter().write(YamlFormat().read(yaml_text)) == html
