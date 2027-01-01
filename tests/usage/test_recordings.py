"""The recordings of the terminal in the documentation work, and every command has one."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

from tests.usage.test_docs_coverage import _commands

ROOT = Path(__file__).parents[2]
DOCS = ROOT / "docs"
STEP = re.compile(r"^Type `([^`]+)`$.*?^Wait\+Screen /([^/]+)/$", flags=re.MULTILINE | re.DOTALL)
SCRIPTS = {
    path.stem: path.read_text(encoding="utf-8")
    for path in sorted((DOCS / "recordings").glob("*.tape"))
    if path.stem != "settings"
}


@pytest.mark.skipif(sys.platform == "win32", reason="the scripts are for bash")
@pytest.mark.parametrize("name", SCRIPTS)
def test_a_recording_shows_what_its_script_waits_for(name: str, workdir: Path) -> None:
    """Otherwise the site isn't published, and nobody knows before the merge."""
    # Finds no dead link this way, but still prints a summary
    (workdir / "lychee.toml").write_text("offline = true\n")
    path = os.pathsep.join([str(Path(sys.executable).parent), os.environ["PATH"]])
    steps = STEP.findall(SCRIPTS[name])
    assert len(steps) == SCRIPTS[name].count("\nType "), "a command waits for nothing"
    for command, expected in steps:
        result = subprocess.run(
            ["bash", "-c", command],
            env={**os.environ, "PATH": path},
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding="utf-8",
            check=False,
        )
        # The screen also has the command itself
        assert re.search(expected, f"{command}\n{result.stdout}"), result.stdout


@pytest.mark.parametrize("name", SCRIPTS)
def test_a_recording_is_written_where_the_pages_look(name: str) -> None:
    assert f"Output site/assets/recordings/{name}.gif\n" in SCRIPTS[name]
    assert "Source docs/recordings/settings.tape\n" in SCRIPTS[name]


def test_pages_show_every_recording_and_no_others() -> None:
    """The build doesn't notice a missing one, because they are made after it."""
    recording = re.compile(r'<img alt="[^"]+" src="\.\./assets/recordings/(\w+)\.gif">')
    pages = DOCS.glob("guides/*.md")
    text = "".join(page.read_text(encoding="utf-8") for page in pages)
    assert "/assets/recordings/demo.gif)" in (ROOT / "README.md").read_text(encoding="utf-8")
    assert sorted(["demo", *recording.findall(text)]) == sorted(SCRIPTS)


def test_every_command_has_a_recording() -> None:
    missing = [name for name in _commands() if f"\nType `bmac {name}" not in SCRIPTS.get(name, "")]
    assert missing == []
