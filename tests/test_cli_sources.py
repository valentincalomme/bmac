"""The CLI never damages a source file, and reports unreadable or invalid ones cleanly."""

from __future__ import annotations

from pathlib import Path

import pytest

from bmac.cli import main


def _write(tmp_path: Path, text: str, name: str = "bookmarks.yaml") -> Path:
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


@pytest.mark.parametrize("command", [["build"], ["build", "--dry-run"], ["check"]])
@pytest.mark.parametrize(
    ("name", "text"),
    [
        ("export.html", '<DL><p><DT><A HREF="https://a.example">A</A></DL>'),
        ("bookmarks.yaml", "output: bookmarks.yaml\nitems:\n  - A: https://a.example\n"),
    ],
)
def test_build_refuses_to_overwrite_its_source(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], command: list[str], name: str, text: str
) -> None:
    source = _write(tmp_path, text, name=name)
    assert main([*command, str(source)]) == 1
    assert source.read_text(encoding="utf-8") == text
    assert "would overwrite it" in capsys.readouterr().err


def test_build_refuses_its_source_under_another_spelling(tmp_path: Path) -> None:
    text = "items:\n  - A: https://a.example\n"
    source = _write(tmp_path, text)
    (tmp_path / "sub").mkdir()
    assert main(["build", str(source), "-o", str(tmp_path / "sub" / ".." / source.name)]) == 1
    assert source.read_text(encoding="utf-8") == text


def test_non_utf8_source_is_reported(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = tmp_path / "bookmarks.yaml"
    source.write_bytes("title: Caf\u00e9\n".encode("latin-1"))
    assert main(["validate", str(source)]) == 1
    assert "is not UTF-8 text" in capsys.readouterr().err


def test_errors_have_one_prefix(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = _write(tmp_path, "items:\n  - nope\n")
    assert main(["validate", str(source)]) == 1
    err = capsys.readouterr().err
    assert err.startswith("error: items[0]: ")


@pytest.mark.parametrize("command", [["build"], ["build", "--dry-run"], ["check"]])
@pytest.mark.parametrize(
    ("names", "setting"),
    [
        pytest.param(("same.yaml", "same.yml"), "", id="names that differ only in extension"),
        pytest.param(("a.yaml", "b.yaml"), "output: x/../out.html\n", id="the same output setting"),
    ],
)
def test_two_sources_cannot_share_an_output(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    command: list[str],
    names: tuple[str, str],
    setting: str,
) -> None:
    """The second one would silently replace the first."""
    one = _write(tmp_path, f"{setting}items:\n  - A: https://a.example\n", name=names[0])
    two = _write(tmp_path, f"{setting}items:\n  - B: https://b.example\n", name=names[1])
    assert main([*command, str(one), str(two)]) == 1
    assert f"{one} and {two} would both write" in capsys.readouterr().err
    assert list(tmp_path.rglob("*.html")) == []
