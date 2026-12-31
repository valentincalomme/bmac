"""include: entries splice in the items of other files."""

from __future__ import annotations

from pathlib import Path

import pytest

from bmac import Bookmark, Folder, Separator, ValidationError, check, read_file


def _write(folder: Path, name: str, text: str) -> Path:
    path = folder / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_include_splices_items_in_place(tmp_path: Path) -> None:
    _write(tmp_path, "parts/python.yaml", "items:\n  - Ruff: https://ruff.example\n  - ---\n")
    _write(tmp_path, "parts/web.toml", 'items = [{ MDN = "https://mdn.example" }]\n')
    source = _write(
        tmp_path,
        "bookmarks.yaml",
        "items:\n"
        "  - First: https://first.example\n"
        "  - include: parts/python.yaml\n"
        "  - title: Web\n"
        "    items:\n"
        "      - include: parts/web.toml\n",
    )
    assert read_file(source).items == (
        Bookmark(title="First", url="https://first.example"),
        Bookmark(title="Ruff", url="https://ruff.example"),
        Separator(),
        Folder(title="Web", items=(Bookmark(title="MDN", url="https://mdn.example"),)),
    )


class TestSettingsOfAnIncludedFile:
    """A file can have its own settings, and they count only when you build it by itself."""

    @pytest.mark.parametrize(
        "setting",
        [
            "title: Part",
            "output: part.html",
            "root: Team",
            "rules: {duplicates: allow, schemes: [https, obsidian]}",
        ],
    )
    def test_they_change_nothing_in_the_main_file(self, tmp_path: Path, setting: str) -> None:
        items = "items:\n  - A: https://a.example\n"
        source = _write(tmp_path, "top.yaml", "title: Top\nitems:\n  - include: part.yaml\n")
        _write(tmp_path, "part.yaml", items)
        without = read_file(source)
        _write(tmp_path, "part.yaml", f"{setting}\n{items}")
        assert read_file(source) == without

    def test_the_main_file_decides_which_schemes_are_accepted(self, tmp_path: Path) -> None:
        """Otherwise a part could relax the rules for everyone without the main file saying so."""
        text = "rules: {schemes: [obsidian]}\nitems:\n  - Note: obsidian://open\n"
        part = _write(tmp_path, "part.yaml", text)
        top = _write(tmp_path, "top.yaml", "items:\n  - include: part.yaml\n")
        assert check(read_file(part)) == ()
        [issue] = check(read_file(top))
        assert "rules.schemes of the file you build" in issue.message

    def test_stricter_rules_do_not_spread_either(self, tmp_path: Path) -> None:
        text = "rules: {schemes: [https]}\nitems:\n  - A: https://a.example\n"
        _write(tmp_path, "part.yaml", text)
        top = "items:\n  - B: http://b.example\n  - include: part.yaml\n"
        assert check(read_file(_write(tmp_path, "top.yaml", top))) == ()

    def test_unknown_keys_are_still_refused(self, tmp_path: Path) -> None:
        _write(tmp_path, "part.yaml", "colour: blue\nitems: []\n")
        source = _write(tmp_path, "top.yaml", "items:\n  - include: part.yaml\n")
        with pytest.raises(ValidationError, match=r"in part\.yaml: colour"):
            read_file(source)


class TestAsFolder:
    """With ``as_folder``, a file becomes one folder that is named by its own title."""

    @pytest.mark.parametrize(
        ("name", "text"),
        [
            ("top.yaml", "items:\n  - {include: python.yaml, as_folder: true}\n"),
            ("top.toml", 'items = [{ include = "python.yaml", as_folder = true }]\n'),
            ("top.json", '{"items": [{"include": "python.yaml", "as_folder": true}]}'),
        ],
    )
    def test_the_title_of_the_file_names_the_folder(
        self, tmp_path: Path, name: str, text: str
    ) -> None:
        _write(tmp_path, "python.yaml", "title: Python\nitems:\n  - Ruff: https://ruff.example\n")
        ruff = Bookmark(title="Ruff", url="https://ruff.example")
        assert read_file(_write(tmp_path, name, text)).items == (
            Folder(title="Python", items=(ruff,)),
        )

    def test_files_in_files_become_folders_in_folders(self, tmp_path: Path) -> None:
        _write(tmp_path, "c.yaml", "title: C\nitems:\n  - Leaf: https://leaf.example\n")
        _write(tmp_path, "b.yaml", "title: B\nitems:\n  - {include: c.yaml, as_folder: true}\n")
        top = "items:\n  - title: A\n    items:\n      - {include: b.yaml, as_folder: true}\n"
        leaf = Bookmark(title="Leaf", url="https://leaf.example")
        folder_c = Folder(title="C", items=(leaf,))
        folder_b = Folder(title="B", items=(folder_c,))
        assert read_file(_write(tmp_path, "top.yaml", top)).items == (
            Folder(title="A", items=(folder_b,)),
        )

    def test_false_is_the_default(self, tmp_path: Path) -> None:
        _write(tmp_path, "part.yaml", "title: Part\nitems:\n  - A: https://a.example\n")
        plain = _write(tmp_path, "plain.yaml", "items:\n  - include: part.yaml\n")
        false = _write(
            tmp_path, "false.yaml", "items:\n  - {include: part.yaml, as_folder: false}\n"
        )
        assert read_file(false) == read_file(plain)

    @pytest.mark.parametrize(
        ("entry", "problem"),
        [
            pytest.param(
                "{include: part.yaml, as_folder: true}",
                "items[0].include: part.yaml needs a title",
                id="a file without a title, as the default title would be a confusing name",
            ),
            pytest.param(
                "{include: part.yaml, as_folder: 'yes'}",
                "items[0].as_folder: must be true or false",
                id="text instead of true",
            ),
            pytest.param("{as_folder: true}", "items[0]: expected url", id="no include"),
            pytest.param(
                "{title: A, url: 'https://a.example', as_folder: true}",
                "items[0].as_folder: Extra inputs",
                id="on a bookmark",
            ),
        ],
    )
    def test_it_refuses(self, tmp_path: Path, entry: str, problem: str) -> None:
        _write(tmp_path, "part.yaml", "items:\n  - A: https://a.example\n")
        source = _write(tmp_path, "top.yaml", f"items:\n  - {entry}\n")
        with pytest.raises(ValidationError) as caught:
            read_file(source)
        assert problem in str(caught.value)


def test_nested_includes_are_relative_to_each_file(tmp_path: Path) -> None:
    _write(tmp_path, "a/b/leaf.yaml", "items:\n  - Leaf: https://leaf.example\n")
    _write(tmp_path, "a/middle.yaml", "items:\n  - include: b/leaf.yaml\n")
    source = _write(tmp_path, "top.yaml", "items:\n  - include: a/middle.yaml\n")
    assert read_file(source).items == (Bookmark(title="Leaf", url="https://leaf.example"),)


def test_includes_work_when_the_format_is_named(tmp_path: Path) -> None:
    _write(tmp_path, "part.toml", 'items = [{ Leaf = "https://leaf.example" }]\n')
    source = _write(tmp_path, "bookmarks", "items:\n  - include: part.toml\n")
    assert read_file(source, "yaml").items == (Bookmark(title="Leaf", url="https://leaf.example"),)


def test_errors_after_an_include_keep_their_written_index(tmp_path: Path) -> None:
    _write(tmp_path, "many.yaml", "items:\n  - A: https://a.example\n  - B: https://b.example\n")
    source = _write(tmp_path, "top.yaml", "items:\n  - include: many.yaml\n  - nope\n")
    with pytest.raises(ValidationError) as caught:
        read_file(source)
    assert [i.path for i in caught.value.issues] == ["items[1]"]


@pytest.mark.parametrize(
    ("files", "message"),
    [
        ({}, "does not exist"),
        ({"part.yaml": "items:\n  - include: top.yaml\n"}, "include cycle"),
        ({"part.yaml": "items:\n  - bad entry\n"}, "in part.yaml: items[0]"),
        ({"part.yaml": "items: [unclosed\n"}, "in part.yaml: invalid YAML"),
        ({"part.yaml": "- A: https://a.example\n"}, "must be a mapping with an items list"),
    ],
)
def test_include_errors_point_at_the_include(
    tmp_path: Path, files: dict[str, str], message: str
) -> None:
    for name, text in files.items():
        _write(tmp_path, name, text)
    source = _write(
        tmp_path, "top.yaml", "items:\n  - Keep: https://k.example\n  - include: part.yaml\n"
    )
    with pytest.raises(ValidationError) as caught:
        read_file(source)
    [issue] = caught.value.issues
    assert issue.path == "items[1].include"
    assert message in issue.message


def test_html_cannot_be_included(tmp_path: Path) -> None:
    _write(tmp_path, "x.html", "<DL></DL>")
    source = _write(tmp_path, "top.yaml", "items:\n  - include: x.html\n")
    with pytest.raises(ValidationError, match="can't be included"):
        read_file(source)


def test_include_needs_a_path(tmp_path: Path) -> None:
    source = _write(tmp_path, "top.yaml", "items:\n  - include: 3\n")
    with pytest.raises(ValidationError, match="must be a file path"):
        read_file(source)


def test_an_included_file_uses_the_nested_layout(tmp_path: Path) -> None:
    """A flat file has folders of its own, so it is unclear where they would go."""
    _write(tmp_path, "part.yaml", "bookmarks:\n  - A: https://a.example\n")
    source = _write(tmp_path, "top.yaml", "items:\n  - include: part.yaml\n")
    with pytest.raises(ValidationError, match="must be a mapping with an items list"):
        read_file(source)


def test_a_file_that_bmac_cannot_read_cannot_be_included(tmp_path: Path) -> None:
    _write(tmp_path, "notes.txt", "items: []")
    source = _write(tmp_path, "top.yaml", "items:\n  - include: notes.txt\n")
    with pytest.raises(ValidationError, match="use a YAML, TOML or JSON file"):
        read_file(source)


def test_items_that_are_not_a_list_are_refused(tmp_path: Path) -> None:
    source = _write(tmp_path, "top.yaml", "items: 3\n")
    with pytest.raises(ValidationError, match="items must be a list"):
        read_file(source)


def test_a_file_without_a_mapping_is_refused(tmp_path: Path) -> None:
    source = _write(tmp_path, "top.yaml", "- A: https://a.example\n")
    with pytest.raises(ValidationError, match="must be a mapping with an items list"):
        read_file(source)
