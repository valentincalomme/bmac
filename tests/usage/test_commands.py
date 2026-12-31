"""Run every command shown in the docs (tests/usage/files/commands.sh)."""

from __future__ import annotations

import shlex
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


def test_every_command_succeeds_in_order(workdir: Path) -> None:
    (workdir / "lychee.toml").write_text("offline = true\n")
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
