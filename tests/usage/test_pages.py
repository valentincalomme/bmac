"""The documentation shows what bmac really prints."""

from __future__ import annotations

import re
import shlex
from pathlib import Path

import pytest

from bmac.cli import main
from tests.usage.conftest import FILES

ROOT = Path(__file__).parents[2]
CONSOLE = re.compile(r"^```console\n(.*?)^```$", flags=re.MULTILINE | re.DOTALL)
INCLUDE = re.compile(r'^--8<-- "([^"]+)"$', flags=re.MULTILINE)


def _sessions(page: Path) -> str:
    """The terminal sessions of a page, with the output that comes from a file filled in."""
    text = "".join(CONSOLE.findall(page.read_text(encoding="utf-8")))
    return INCLUDE.sub(lambda m: (ROOT / m[1]).read_text(encoding="utf-8").rstrip("\n"), text)


PAGES = {
    page.relative_to(ROOT / "docs").as_posix(): session
    for page in sorted((ROOT / "docs").rglob("*.md"))
    if (session := _sessions(page))
}


def test_pages_with_a_terminal_were_found() -> None:
    assert "start/index.md" in PAGES


@pytest.mark.usefixtures("workdir")
@pytest.mark.parametrize("page", PAGES)
def test_a_page_works_from_top_to_bottom(page: str, capsys: pytest.CaptureFixture[str]) -> None:
    """Commands build on the ones above them, as they do for someone who follows the page."""
    replayed = ""
    for line in PAGES[page].splitlines():
        if line.startswith("$ "):
            program, *arguments = shlex.split(line.removeprefix("$ "))
            assert program == "bmac", f"{line} is not a command that this test can run"
            main(arguments)
            printed = capsys.readouterr()
            # Warnings come before the result, as on a real terminal
            # Windows prints paths with a backslash, and the pages show the other one
            output = (printed.err + printed.out).replace("\\", "/")
            replayed += f"{line}\n{output}"
    assert replayed == PAGES[page]


def test_the_tutorial_shows_the_converted_file(workdir: Path) -> None:
    main(["convert", "exported.html", "converted.yaml", "--strip-dates"])
    converted = (workdir / "converted.yaml").read_text(encoding="utf-8")
    assert converted == (FILES / "imported.yaml").read_text(encoding="utf-8")
