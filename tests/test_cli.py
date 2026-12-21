"""The CLI wires files to the library and reports failures with exit codes."""

from __future__ import annotations

from pathlib import Path

import pytest

from bmac.cli import main


def _write(tmp_path: Path, text: str, name: str = "bookmarks.yaml") -> Path:
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def test_build_writes_html_next_to_the_source(tmp_path: Path) -> None:
    source = _write(tmp_path, "items:\n  - A: https://a.example\n")
    assert main(["build", str(source)]) == 0
    assert 'HREF="https://a.example"' in (tmp_path / "bookmarks.html").read_text()


def test_build_with_output_and_root(tmp_path: Path) -> None:
    source = _write(tmp_path, "items:\n  - A: https://a.example\n")
    output = tmp_path / "out" / "b.html"
    assert main(["build", str(source), "-o", str(output), "--root", "Team"]) == 0
    assert "<H3>Team</H3>" in output.read_text()


def test_build_fails_on_errors_and_writes_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = _write(tmp_path, "items:\n  - A: https://a.example\n  - B: https://a.example\n")
    assert main(["build", str(source)]) == 1
    assert not (tmp_path / "bookmarks.html").exists()
    assert "items[1].url: duplicate of items[0]" in capsys.readouterr().err


def test_validate_passes_with_warnings(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = _write(tmp_path, "items:\n  - A: 'javascript:void(0)'\n")
    assert main(["validate", str(source)]) == 0
    assert "warning: items[0].url" in capsys.readouterr().err


def test_shape_errors_exit_non_zero(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = _write(tmp_path, "items:\n  - nope\n")
    assert main(["validate", str(source)]) == 1
    assert "items[0]" in capsys.readouterr().err


def test_unsupported_extension(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = _write(tmp_path, "{}", name="bookmarks.json")
    assert main(["validate", str(source)]) == 1
    assert "supported extensions" in capsys.readouterr().err


def test_missing_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["validate", str(tmp_path / "missing.yaml")]) == 1
    assert "error:" in capsys.readouterr().err
