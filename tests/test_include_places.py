"""Messages about a merged collection lead to the file where an entry is written."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from pathlib import Path

import pytest

from bmac.cli import main

Messages = Callable[..., list[str]]


@pytest.fixture
def messages(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> Messages:
    """Write files, run a command on ``main.yaml``, and return what it says is wrong."""
    monkeypatch.chdir(tmp_path)

    def run(files: Mapping[str, str], command: str = "validate") -> list[str]:
        for name, text in files.items():
            Path(name).write_text(text, encoding="utf-8")
        main([command, "main.yaml"])
        lines = capsys.readouterr().err.splitlines()
        return [line.removeprefix("main.yaml: ") for line in lines]

    return run


BOTH = "items:\n  - include: a.yaml\n  - include: b.yaml\n"
TWO = "items:\n  - One: https://one.example\n  - Two: https://two.example\n"


class TestTheFileWithTheProblem:
    """A problem in an included file names that file."""

    @pytest.mark.parametrize(
        ("entry", "message"),
        [
            pytest.param(
                "{title: Again, url: 'https://two.example'}",
                "error: {}.url: duplicate of items[1] in a.yaml",
                id="duplicate",
            ),
            pytest.param(
                "{title: Again, url: 'https://TWO.example'}",
                "error: {}.url: duplicate of items[1] in a.yaml, written as https://two.example",
                id="duplicate with another spelling",
            ),
            pytest.param(
                "{title: ' ', url: 'https://b.example'}",
                "warning: {}.title: the title is blank",
                id="blank title",
            ),
            pytest.param(
                "{title: Later, items: []}", "error: {}: folder 'Later' is empty", id="empty folder"
            ),
            pytest.param(
                "{title: Note, url: 'obsidian://open'}",
                "error: {}.url: scheme 'obsidian' is not accepted; to accept it, "
                "list it with the others that you use in rules.schemes of the file you build",
                id="scheme",
            ),
        ],
    )
    def test_every_check_names_it(self, messages: Messages, entry: str, message: str) -> None:
        b = f"items:\n  - B: https://first.example\n  - {entry}\n"
        found = messages({"main.yaml": BOTH, "a.yaml": TWO, "b.yaml": b})
        assert found == [message.format("items[1].include: in b.yaml: items[1]")]

    def test_a_second_toolbar_names_both_files(self, messages: Messages) -> None:
        a, b = (
            f"items:\n  - {{title: Bar, toolbar: true, items: [{{X: 'https://{name}.example'}}]}}\n"
            for name in "ab"
        )
        [message] = messages({"main.yaml": BOTH, "a.yaml": a, "b.yaml": b})
        assert message == (
            "error: items[1].include: in b.yaml: items[0]: "
            "only one folder can be the toolbar; items[0] in a.yaml is"
        )

    def test_a_toolbar_lost_to_a_root_folder_is_found_too(self, messages: Messages) -> None:
        a = "items:\n  - {title: Bar, toolbar: true, items: [{X: 'https://x.example'}]}\n"
        main_file = "root: Team\nitems:\n  - include: a.yaml\n"
        [message] = messages({"main.yaml": main_file, "a.yaml": a}, "build")
        assert message.startswith("warning: items[0].include: in a.yaml: items[0]: 'Bar' won't be")

    def test_every_include_on_the_way_is_named(self, messages: Messages) -> None:
        [message] = messages(
            {
                "main.yaml": "items:\n  - include: a.yaml\n",
                "a.yaml": "items:\n  - One: https://one.example\n  - include: b.yaml\n",
                "b.yaml": "items:\n  - title: In\n    items:\n      - Again: https://one.example\n",
            }
        )
        assert message == (
            "error: items[0].include: in a.yaml: items[1].include: in b.yaml: "
            "items[0].items[0].url: duplicate of items[0] in a.yaml"
        )

    def test_a_file_that_becomes_a_folder_counts_its_own_entries(self, messages: Messages) -> None:
        main_file = "items:\n  - include: a.yaml\n  - {include: b.yaml, as_folder: true}\n"
        b = "title: B\nitems:\n  - B: https://b.example\n  - Again: https://one.example\n"
        [message] = messages({"main.yaml": main_file, "a.yaml": TWO, "b.yaml": b})
        assert message == (
            "error: items[1].include: in b.yaml: items[1].url: duplicate of items[0] in a.yaml"
        )

    def test_the_folder_of_an_empty_file_is_where_it_is_included(self, messages: Messages) -> None:
        main_file = "items:\n  - include: a.yaml\n  - {include: b.yaml, as_folder: true}\n"
        files = {"main.yaml": main_file, "a.yaml": TWO, "b.yaml": "title: B\nitems: []\n"}
        assert messages(files) == ["error: items[1]: folder 'B' is empty"]

    def test_a_pattern_names_the_file_that_it_matched(self, messages: Messages) -> None:
        b = "items:\n  - Again: https://one.example\n"
        files = {"main.yaml": 'items:\n  - include: "[ab].yaml"\n', "a.yaml": TWO, "b.yaml": b}
        assert messages(files) == [
            "error: items[0].include: in b.yaml: items[0].url: duplicate of items[0] in a.yaml"
        ]

    def test_a_flat_file_is_named_too(self, messages: Messages) -> None:
        b = "bookmarks:\n  - {title: Again, url: 'https://one.example', folder: Python}\n"
        assert messages({"main.yaml": BOTH, "a.yaml": TWO, "b.yaml": b}) == [
            "error: items[1].include: in b.yaml: bookmarks[0].url: duplicate of items[0] in a.yaml"
        ]


class TestTheMainFile:
    """The file that you build has no include to name."""

    def test_entries_after_an_include_keep_their_number(self, messages: Messages) -> None:
        main_file = (
            "items:\n"
            "  - include: a.yaml\n"
            "  - title: Folder\n"
            "    items:\n"
            "      - include: b.yaml\n"
            "      - Again: https://one.example\n"
        )
        b = "items:\n  - B: https://b.example\n  - C: https://c.example\n"
        assert messages({"main.yaml": main_file, "a.yaml": TWO, "b.yaml": b}) == [
            "error: items[1].items[1].url: duplicate of items[0] in a.yaml"
        ]

    def test_it_is_called_the_main_file(self, messages: Messages) -> None:
        main_file = "items:\n  - One: https://one.example\n  - include: a.yaml\n"
        [message] = messages({"main.yaml": main_file, "a.yaml": TWO})
        assert message.endswith("in a.yaml: items[0].url: duplicate of items[0] in the main file")


class TestTheSameFile:
    """A message about two entries names a file only when that helps."""

    def test_a_duplicate_within_a_file_needs_no_name(self, messages: Messages) -> None:
        a = "items:\n  - One: https://one.example\n  - Again: https://one.example\n"
        assert messages({"main.yaml": "items:\n  - include: a.yaml\n", "a.yaml": a}) == [
            "error: items[0].include: in a.yaml: items[1].url: duplicate of items[0]"
        ]

    def test_a_file_included_twice_is_not_a_duplicate_of_itself(self, messages: Messages) -> None:
        """Without the name, items[0] would seem to be a duplicate of items[0]."""
        a = "items:\n  - One: https://one.example\n"
        main_file = "items:\n  - include: a.yaml\n  - include: a.yaml\n"
        assert messages({"main.yaml": main_file, "a.yaml": a}) == [
            "error: items[1].include: in a.yaml: items[0].url: duplicate of items[0] in a.yaml"
        ]


class TestAFlatFile:
    """bmac makes the folders of a flat file, so only the numbers of its list mean something."""

    def test_problems_are_counted_in_the_list(self, messages: Messages) -> None:
        flat = (
            "bookmarks:\n"
            "  - {title: A, url: 'https://a.example', folder: X}\n"
            "  - {title: B, url: 'https://b.example'}\n"
            "  - {title: ' ', url: 'https://c.example', folder: X/Y}\n"
            "  - Again: https://a.example\n"
        )
        assert messages({"main.yaml": flat}) == [
            "error: bookmarks[3].url: duplicate of bookmarks[0]",
            "warning: bookmarks[2].title: the title is blank",
        ]

    def test_a_folder_is_where_a_bookmark_first_names_it(self, messages: Messages) -> None:
        """Nobody writes the folder itself, so it has no number of its own."""
        flat = (
            "toolbar_folder: Bar\n"
            "root: Team\n"
            "bookmarks:\n"
            "  - A: https://a.example\n"
            "  - {title: B, url: 'https://b.example', folder: Bar}\n"
            "  - {title: C, url: 'https://c.example', folder: Bar}\n"
        )
        [message] = messages({"main.yaml": flat}, "build")
        assert message.startswith("warning: bookmarks[1].folder: 'Bar' won't be the toolbar")
