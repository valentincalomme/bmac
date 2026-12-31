"""`bmac fmt` changes the layout of a file, and nothing else."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st

from bmac import FormatError, UnsupportedFormatError, YamlFormat, _format, format_yaml
from bmac.cli import main

MESSY = """# Our links

title:   Team   # shown in the browser
items:
-   title: "Yes"
    url:    https://a.example
    tags: [ x,y ]
- ---
# The rest
-   B:   https://b.example
-   include:   c.yaml
    as_folder:   true
"""
TIDY = """# Our links

title: Team     # shown in the browser
items:
  - title: "Yes"
    url: https://a.example
    tags: [x, y]
  - ---
# The rest
  - B: https://b.example
  - include: c.yaml
    as_folder: true
"""


def test_layout_is_fixed_and_comments_stay() -> None:
    assert format_yaml(MESSY) == TIDY


def test_a_formatted_file_stays_the_same() -> None:
    assert format_yaml(TIDY) == TIDY


def test_long_text_is_not_wrapped() -> None:
    text = f"items:\n  - title: A\n    url: https://a.example\n    description: {'word ' * 60}end\n"
    assert format_yaml(text) == text


def test_text_that_looks_like_the_name_of_a_separator_is_kept() -> None:
    text = "items:\n  - separator: https://a.example\n  - ---\n  - separator_: https://b.example\n"
    assert format_yaml(text) == text


@pytest.mark.parametrize("text", ["", "# only a comment\n", "text\n"])
def test_a_file_without_a_list_or_mapping_is_left_alone(text: str) -> None:
    assert format_yaml(text) == text


# Words that YAML 1.1 and 1.2 read differently, such as yes, next to ordinary text
WORDS = st.sampled_from(["yes", "NO", "012", "1_0", "1:30", "2024-01-02", "~", "a: b", "---", "é"])


@given(st.lists(st.fixed_dictionaries({"title": WORDS | st.text(), "url": WORDS})))
def test_the_meaning_never_changes(items: list[dict[str, str]]) -> None:
    text = YamlFormat().write(YamlFormat().read("items: []")) + "extra:\n"
    text += "".join(f"- {item!r}\n" for item in items if item["title"].isalnum())
    once = format_yaml(text)
    assert YamlFormat().load(once) == YamlFormat().load(text)
    assert format_yaml(once) == once


def test_stops_when_the_result_would_mean_something_else(monkeypatch: pytest.MonkeyPatch) -> None:
    """No file is known for which this happens. It would replace what someone wrote by hand."""
    monkeypatch.setattr(_format, "_replace_separators", lambda data, _name: data.clear())
    with pytest.raises(FormatError, match="would change what this file means"):
        format_yaml(TIDY)


def test_what_the_other_library_refuses_is_an_error_of_bmac() -> None:
    with pytest.raises(FormatError, match="can't format this file"):
        _format._load("title: A\ntitle: B\nitems: []\n")


def test_missing_package_explains_the_extra(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("ruamel.yaml", "ruamel.yaml.error"):
        monkeypatch.setitem(sys.modules, name, None)
    with pytest.raises(UnsupportedFormatError, match=r"bmac\[fmt\]"):
        format_yaml(MESSY)


def test_command_rewrites_files_once(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = tmp_path / "links.yml"
    source.write_text(MESSY, encoding="utf-8")
    assert main(["fmt", str(source)]) == 0
    assert capsys.readouterr().out == f"formatted {source}\n"
    assert source.read_text(encoding="utf-8") == TIDY
    assert main(["fmt", str(source)]) == 0
    assert capsys.readouterr().out == "nothing to format\n"


def test_check_only_says_what_would_change(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = tmp_path / "links.yml"
    source.write_text(MESSY, encoding="utf-8")
    assert main(["fmt", "--check", str(source)]) == 1
    assert f"{source} would change" in capsys.readouterr().err
    assert source.read_text(encoding="utf-8") == MESSY


def test_a_broken_file_stops_everything(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    broken, messy = tmp_path / "broken.yaml", tmp_path / "messy.yaml"
    broken.write_text("items: [", encoding="utf-8")
    messy.write_text(MESSY, encoding="utf-8")
    assert main(["fmt", str(messy), str(broken)]) == 1
    assert f"{broken}: error: invalid YAML" in capsys.readouterr().err
    assert messy.read_text(encoding="utf-8") == MESSY


def test_only_yaml_is_formatted(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["fmt", str(tmp_path / "bookmarks.toml")]) == 1
    assert "is not YAML" in capsys.readouterr().err
