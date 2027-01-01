"""The documentation shows what bmac really prints."""

from __future__ import annotations

import re
import shlex
from pathlib import Path

import pytest

from bmac.cli import main
from tests.conftest import Compare
from tests.usage.conftest import FILES

ROOT = Path(__file__).parents[2]
DOCS = ROOT / "docs"
CONSOLE = re.compile(r"^```console\n(.*?)^```$", flags=re.MULTILINE | re.DOTALL)
COMMAND = re.compile(r"^\$ (.+\n)((?:(?!\$ ).*\n)*)", flags=re.MULTILINE)
INCLUDE = re.compile(r'--8<-- "([^"]+)"\n')

PAGES = [
    page.relative_to(DOCS).as_posix()
    for page in sorted(DOCS.rglob("*.md"))
    if CONSOLE.search(page.read_text(encoding="utf-8"))
]


def test_pages_with_a_terminal_were_found() -> None:
    assert "start/index.md" in PAGES


@pytest.mark.usefixtures("workdir")
@pytest.mark.parametrize("page", PAGES)
def test_a_page_works_from_top_to_bottom(
    page: str, capsys: pytest.CaptureFixture[str], compare: Compare
) -> None:
    """Commands build on the ones above them, as they do for someone who follows the page."""

    def replay(block: re.Match[str]) -> str:
        lines = ""
        for command, shown in COMMAND.findall(block[1]):
            program, *arguments = shlex.split(command)
            assert program == "bmac", f"{command} is not a command that this test can run"
            main(arguments)
            printed = capsys.readouterr()
            # Warnings come before the result, as on a real terminal
            # Windows prints paths with a backslash, and the pages show the other one
            output = (printed.err + printed.out).replace("\\", "/")
            if include := INCLUDE.fullmatch(shown):
                compare(ROOT / include[1], output)
                output = shown
            lines += f"$ {command}{output}"
        return f"```console\n{lines}```"

    path = DOCS / page
    compare(path, CONSOLE.sub(replay, path.read_text(encoding="utf-8")))


@pytest.mark.usefixtures("workdir")
def test_the_tutorial_shows_the_converted_file(compare: Compare) -> None:
    main(["convert", "exported.html", "converted.yaml", "--strip-dates"])
    compare(FILES / "imported.yaml", Path("converted.yaml").read_text(encoding="utf-8"))
