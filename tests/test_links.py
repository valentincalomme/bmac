"""Dead-link checking hands the source files to the external deadlink tool."""

from __future__ import annotations

import os
import stat
import sys
from pathlib import Path

import pytest

from bmac import MissingToolError, check_links
from bmac.cli import main

pytestmark = pytest.mark.skipif(sys.platform == "win32", reason="fake tool is a shell script")


@pytest.fixture
def fake_deadlink(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Put a stand-in ``deadlink`` on PATH that logs its arguments and exits with $CODE."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    log = tmp_path / "calls.log"
    script = bin_dir / "deadlink"
    script.write_text(f'#!/bin/sh\necho "$@" >> {log}\nexit "${{CODE:-0}}"\n')
    script.chmod(script.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setattr(sys, "executable", str(tmp_path / "no-python-here" / "python"))
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ.get('PATH', '')}")
    return log


def _source(tmp_path: Path, text: str = "items:\n  - A: https://a.example\n") -> Path:
    path = tmp_path / "bookmarks.yaml"
    path.write_text(text, encoding="utf-8")
    return path


def test_passes_files_to_deadlink_check(tmp_path: Path, fake_deadlink: Path) -> None:
    source = _source(tmp_path)
    assert check_links([source]) == 0
    assert fake_deadlink.read_text(encoding="utf-8").strip() == f"check {source}"


def test_exit_code_is_passed_through(
    tmp_path: Path, fake_deadlink: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("CODE", "1")
    assert main(["links", str(_source(tmp_path))]) == 1
    assert fake_deadlink.exists()


def test_invalid_sources_fail_before_checking(tmp_path: Path, fake_deadlink: Path) -> None:
    assert main(["links", str(_source(tmp_path, "items:\n  - nope\n"))]) == 1
    assert not fake_deadlink.exists()


def test_missing_tool_explains_the_extra(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "executable", str(tmp_path / "python"))
    monkeypatch.setenv("PATH", str(tmp_path))
    with pytest.raises(MissingToolError, match=r"bmac\[links\]"):
        check_links([_source(tmp_path)])
    assert main(["links", str(_source(tmp_path))]) == 1
    assert "bmac[links]" in capsys.readouterr().err
