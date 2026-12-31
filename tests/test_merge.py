"""`--merge` puts several files in one HTML file, without a main file that includes them."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

from bmac.cli import main

Write = Callable[[str, str], None]

WORK = "title: Work\nitems:\n  - Docs: https://docs.example\n  - Wiki: https://wiki.example\n"
HOME = "title: Home\nitems:\n  - title: Food\n    items:\n      - Recipes: https://food.example\n"
MERGE = ["build", "--merge", "work.yaml", "home.yaml", "-o", "all.html"]


@pytest.fixture
def write(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Write:
    """Start with two files in the current directory, and return how to write another."""
    monkeypatch.chdir(tmp_path)

    def run(name: str, text: str) -> None:
        Path(name).write_text(text, encoding="utf-8")

    run("work.yaml", WORK)
    run("home.yaml", HOME)
    return run


class TestTheResult:
    """It is the same as building a file that includes the others."""

    @pytest.mark.parametrize("options", [[], ["--root", "All"]])
    def test_it_equals_a_main_file_with_an_include_for_each(
        self, write: Write, options: list[str]
    ) -> None:
        write("main.yaml", "items:\n  - include: work.yaml\n  - include: home.yaml\n")
        assert main(["build", "main.yaml", *options]) == 0
        assert main([*MERGE, *options]) == 0
        assert Path("all.html").read_bytes() == Path("main.html").read_bytes()

    def test_flat_files_and_files_with_includes_can_be_merged(self, write: Write) -> None:
        write("work.yaml", "items:\n  - include: part.yaml\n")
        write("part.yaml", "items:\n  - Part: https://part.example\n")
        flat = "{title: Flat, url: 'https://flat.example', folder: F}"
        write("home.yaml", f"bookmarks:\n  - {flat}\n")
        assert main(MERGE) == 0
        html = Path("all.html").read_text(encoding="utf-8")
        assert html.index("Part") < html.index("Flat")

    def test_settings_in_the_files_are_left_out(self, write: Write) -> None:
        write("work.yaml", f"output: work.html\nroot: Office\n{WORK}")
        assert main(MERGE) == 0
        assert not Path("work.html").exists()
        assert "Office" not in Path("all.html").read_text(encoding="utf-8")


@pytest.mark.usefixtures("write")
class TestCheck:
    """`bmac check` takes the same options, and says how to bring the HTML up to date."""

    def test_it_passes_after_a_build(self) -> None:
        assert main(MERGE) == 0
        assert main(["check", *MERGE[1:]]) == 0

    def test_it_names_the_command_to_run(self, capsys: pytest.CaptureFixture[str]) -> None:
        assert main(["check", *MERGE[1:]]) == 1
        assert capsys.readouterr().err == (
            "all.html is missing; run: bmac build --merge work.yaml home.yaml --output all.html\n"
        )


class TestMistakes:
    """Nothing is written, and each message says which of the files to correct."""

    @pytest.mark.parametrize(
        ("home", "message"),
        [
            pytest.param(
                "items:\n  - Again: https://wiki.example\n",
                "all.html: error: in home.yaml: items[0].url: duplicate of items[1] in work.yaml",
                id="a URL that is in both files",
            ),
            pytest.param(
                "bookmarks:\n  - {title: Again, url: 'https://wiki.example'}\n",
                "all.html: error: in home.yaml: bookmarks[0].url: "
                "duplicate of items[1] in work.yaml",
                id="the same in a flat file",
            ),
            pytest.param(
                "items:\n  - include: part.yaml\n",
                "all.html: error: in home.yaml: items[0].include: in part.yaml: items[0].url: "
                "duplicate of items[0] in work.yaml",
                id="a URL in a file that one of them includes",
            ),
            pytest.param(
                "items:\n  - nope\n",
                "home.yaml: error: items[0]: expected a bookmark, a folder or '---', got 'nope'",
                id="a file that is invalid by itself",
            ),
        ],
    )
    def test_messages(
        self, write: Write, capsys: pytest.CaptureFixture[str], home: str, message: str
    ) -> None:
        write("part.yaml", "items:\n  - Again: https://docs.example\n")
        write("home.yaml", home)
        assert main(MERGE) == 1
        assert capsys.readouterr().err.splitlines() == [message]
        assert not Path("all.html").exists()

    def test_a_toolbar_folder_that_goes_into_the_root_gives_a_warning(
        self, write: Write, capsys: pytest.CaptureFixture[str]
    ) -> None:
        bar = "items:\n  - {title: Bar, toolbar: true, items: [{A: 'https://a.example'}]}\n"
        write("home.yaml", bar)
        assert main([*MERGE, "--root", "All"]) == 0
        assert "all.html: warning: in home.yaml: items[0]: 'Bar'" in capsys.readouterr().err

    @pytest.mark.usefixtures("write")
    def test_it_needs_an_output(self, capsys: pytest.CaptureFixture[str]) -> None:
        with pytest.raises(SystemExit):
            main(["build", "--merge", "work.yaml", "home.yaml"])
        assert "--merge needs --output" in capsys.readouterr().err

    @pytest.mark.usefixtures("write")
    @pytest.mark.parametrize("source", ["work.yaml", "home.yaml"])
    def test_it_never_overwrites_a_source(
        self, capsys: pytest.CaptureFixture[str], source: str
    ) -> None:
        before = Path(source).read_bytes()
        assert main([*MERGE[:-1], source]) == 1
        assert "would overwrite it" in capsys.readouterr().err
        assert Path(source).read_bytes() == before
