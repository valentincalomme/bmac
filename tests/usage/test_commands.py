"""Run every command shown in the docs (tests/usage/files/commands.sh)."""

from __future__ import annotations

import os
import shlex
import stat
import sys
from pathlib import Path

import pytest

from bmac.cli import main
from tests.usage.conftest import FILES

COMMANDS = [
    line
    for line in (FILES / "commands.sh").read_text(encoding="utf-8").splitlines()
    if line.startswith("bmac ")
]


def test_commands_were_found() -> None:
    assert len(COMMANDS) >= 6


@pytest.fixture
def offline_deadlink(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A stand-in deadlink that reports every link alive, so no network is needed."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    script = bin_dir / "deadlink"
    script.write_text("#!/bin/sh\nexit 0\n")
    script.chmod(script.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setattr(sys, "executable", str(tmp_path / "no-python-here" / "python"))
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ.get('PATH', '')}")


@pytest.mark.skipif(sys.platform == "win32", reason="stand-in deadlink is a shell script")
@pytest.mark.usefixtures("offline_deadlink")
def test_every_command_succeeds_in_order(workdir: Path) -> None:
    for line in COMMANDS:
        assert main(shlex.split(line)[1:]) == 0, line
    assert Path("bookmarks.html").is_file()
    assert Path("site/links.html").is_file()
    assert Path("imported.yaml").is_file()
    assert Path("imported.toml").is_file()
    assert "Bookmarks bar" in Path("from-chrome.yaml").read_text(encoding="utf-8")


@pytest.mark.parametrize("line", COMMANDS)
def test_commands_are_bmac_commands(line: str) -> None:
    assert shlex.split(line)[1] in {"build", "check", "convert", "validate", "links", "fmt"}
