"""include: takes a pattern, and then includes every file that it matches."""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

import pytest

from bmac import Bookmark, Folder, ValidationError, check, read_file


def _links(folder: Path, names: Iterable[str]) -> None:
    """Make files with one bookmark each, whose title is the name of the file."""
    for number, name in enumerate(names):
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        text = f'items:\n  - {{title: "{name}", url: "https://{number}.example"}}\n'
        path.write_text(text, encoding="utf-8")


def _main(folder: Path, *patterns: str) -> Path:
    source = folder / "main.yaml"
    entries = "".join(f'  - include: "{pattern}"\n' for pattern in patterns)
    source.write_text(f"items:\n{entries}", encoding="utf-8")
    return source


def _included(source: Path) -> list[str]:
    return [item.title for item in read_file(source).items if isinstance(item, Bookmark)]


class TestWhatAPatternMatches:
    """Patterns work as in a shell."""

    @pytest.mark.parametrize(
        ("pattern", "expected"),
        [
            ("links/*.yaml", ["links/a.yaml", "links/b1.yaml"]),
            ("links/b?.yaml", ["links/b1.yaml"]),
            ("links/[a]*.yaml", ["links/a.yaml"]),
            ("links/**/*.yaml", ["links/a.yaml", "links/b1.yaml", "links/deep/er/c.yaml"]),
            ("**/*.yaml", ["links/a.yaml", "links/b1.yaml", "links/deep/er/c.yaml"]),
            ("links/.*.yaml", ["links/.hidden.yaml"]),
        ],
    )
    def test_matches(self, tmp_path: Path, pattern: str, expected: list[str]) -> None:
        names = ["links/a.yaml", "links/b1.yaml", "links/deep/er/c.yaml", "links/.hidden.yaml"]
        _links(tmp_path, names)
        assert _included(_main(tmp_path, pattern)) == expected

    def test_the_file_with_the_pattern_is_left_out(self, tmp_path: Path) -> None:
        """So the main file can be next to its parts."""
        _links(tmp_path, ["a.yaml", "z.yaml"])
        assert _included(_main(tmp_path, "*.yaml")) == ["a.yaml", "z.yaml"]

    def test_a_folder_that_matches_is_left_out(self, tmp_path: Path) -> None:
        _links(tmp_path, ["a.yaml", "folder.yaml/b.yaml"])
        assert _included(_main(tmp_path, "*.yaml")) == ["a.yaml"]

    def test_a_file_with_exactly_that_name_comes_first(self, tmp_path: Path) -> None:
        """Brackets are common in file names, and such an include worked before patterns did."""
        _links(tmp_path, ["[a].yaml", "a.yaml"])
        assert _included(_main(tmp_path, "[a].yaml")) == ["[a].yaml"]


class TestOrder:
    """The same files always give the same HTML, on every system."""

    def test_files_are_in_the_order_of_their_paths(self, tmp_path: Path) -> None:
        names = ["b.yaml", "a/z.yaml", "a-b.yaml", "Z.yaml", "10.yaml", "9.yaml"]
        _links(tmp_path, names)
        assert _included(_main(tmp_path, "**/*.yaml")) == [
            "10.yaml",
            "9.yaml",
            "Z.yaml",
            "a-b.yaml",
            "a/z.yaml",
            "b.yaml",
        ]

    def test_they_go_where_the_include_is(self, tmp_path: Path) -> None:
        _links(tmp_path, ["links/a.yaml", "links/b.yaml", "first.yaml", "last.yaml"])
        source = _main(tmp_path, "first.yaml", "links/*.yaml", "last.yaml")
        assert _included(source) == ["first.yaml", "links/a.yaml", "links/b.yaml", "last.yaml"]

    def test_with_as_folder_each_file_becomes_a_folder(self, tmp_path: Path) -> None:
        """One file per folder, without listing the files or repeating their titles."""
        for name, title in (("1", "Web"), ("2", "Python")):
            text = f"title: {title}\nitems:\n  - {title}: https://{title}.example\n"
            (tmp_path / f"{name}.yaml").write_text(text, encoding="utf-8")
        source = tmp_path / "main.yaml"
        text = 'items:\n  - {include: "[0-9].yaml", as_folder: true}\n'
        source.write_text(text, encoding="utf-8")
        assert read_file(source).items == tuple(
            Folder(title=title, items=(Bookmark(title=title, url=f"https://{title}.example"),))
            for title in ("Web", "Python")
        )


class TestMistakes:
    """What is most likely not meant stops the build."""

    @pytest.mark.parametrize(
        ("pattern", "problem"),
        [
            pytest.param("lniks/*.yaml", "no file matches lniks/*.yaml", id="nothing matches"),
            pytest.param("links", "use a pattern such as links/*.yaml", id="a folder"),
            pytest.param("links/*", "notes.txt can't be included", id="a file of another kind"),
        ],
    )
    def test_it_refuses(self, tmp_path: Path, pattern: str, problem: str) -> None:
        _links(tmp_path, ["links/a.yaml"])
        (tmp_path / "links/notes.txt").write_text("", encoding="utf-8")
        with pytest.raises(ValidationError) as caught:
            read_file(_main(tmp_path, pattern))
        [issue] = caught.value.issues
        assert issue.path == "items[0].include"
        assert problem in issue.message

    def test_files_that_match_each_other_are_a_cycle(self, tmp_path: Path) -> None:
        _links(tmp_path, ["a.yaml"])
        (tmp_path / "b.yaml").write_text('items:\n  - include: "*.yaml"\n', encoding="utf-8")
        with pytest.raises(ValidationError, match="include cycle"):
            read_file(_main(tmp_path, "*.yaml"))

    def test_a_file_that_is_also_listed_by_itself_gives_duplicates(self, tmp_path: Path) -> None:
        _links(tmp_path, ["links/a.yaml", "links/b.yaml"])
        [issue] = check(read_file(_main(tmp_path, "links/b.yaml", "links/*.yaml")))
        assert "duplicate of" in issue.message
