"""One bad bookmark in a browser export doesn't have to stop the whole import."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from bmac.cli import main

HTML = """<DL><p>
<DT><A HREF="noscheme">Bad</A>
<DT><H3 ICON="odd">F</H3>
<DL><p>
<DT><A HREF="https://a.example">Good</A>
<DT><A>Worse</A>
</DL><p>
</DL><p>"""
CHROME = json.dumps(
    {
        "roots": {
            "other": {
                "type": "folder",
                "name": "Other",
                "children": [
                    {"type": "url", "name": "Bad", "url": "noscheme"},
                    {"type": "url", "name": "Good", "url": "https://a.example"},
                    {"type": "weird"},
                    {"type": "folder", "name": "F", "children": 3},
                ],
            }
        }
    }
)
EXPORTS = pytest.mark.parametrize(
    ("text", "fmt", "places"),
    [
        pytest.param(HTML, "html", ["items[0].url", "items[1].items[1].url"], id="html"),
        pytest.param(
            CHROME,
            "chrome-json",
            [f"roots.other.children[{end}" for end in ("0].url", "2].type", "3].children")],
            id="chrome",
        ),
    ],
)


@EXPORTS
def test_every_bad_bookmark_is_reported_at_once(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], text: str, fmt: str, places: list[str]
) -> None:
    """Correcting a large export one message at a time takes forever."""
    source, output = tmp_path / "export", tmp_path / "out.yaml"
    source.write_text(text, encoding="utf-8")
    assert main(["convert", "--from", fmt, str(source), str(output)]) == 1
    lines = capsys.readouterr().err.splitlines()
    assert len(lines) == len(places)
    for line, place in zip(lines, places, strict=True):
        assert f"error: {place}: " in line
    assert not output.exists()


@EXPORTS
def test_bad_bookmarks_can_be_skipped(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], text: str, fmt: str, places: list[str]
) -> None:
    """The others arrive, and a warning says which ones didn't."""
    source, output = tmp_path / "export", tmp_path / "out.yaml"
    source.write_text(text, encoding="utf-8")
    assert main(["convert", "--from", fmt, "--on-error", "skip", str(source), str(output)]) == 0
    skipped = [line for line in capsys.readouterr().err.splitlines() if "(skipped)" in line]
    assert len(skipped) == len(places)
    for line, place in zip(skipped, places, strict=True):
        assert f"warning: {place}: " in line
    result = output.read_text(encoding="utf-8")
    assert "Good: https://a.example" in result
    assert "Bad" not in result


def test_a_file_that_you_write_has_to_be_corrected(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = tmp_path / "bookmarks.yaml"
    source.write_text("items:\n  - A: noscheme\n", encoding="utf-8")
    command = ["convert", "--on-error", "skip", str(source), str(tmp_path / "out.json")]
    assert main(command) == 1
    assert "only a browser export can skip" in capsys.readouterr().err
