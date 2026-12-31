"""Rules on a folder: what it takes from around it, and what it decides by itself."""

from __future__ import annotations

from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st

from bmac import Bookmark, BookmarkFile, Folder, Rules, ValidationError, YamlFormat, check
from bmac._urls import comparable_url
from bmac.cli import main
from tests.conftest import Load


def _messages(load: Load, source: str) -> list[str]:
    return [str(issue) for issue in check(load(source))]


class TestInheritance:
    """A folder follows the rules around it, except for those that it names."""

    def test_a_folder_replaces_only_the_rules_that_it_names(self, load: Load) -> None:
        source = """
rules: {schemes: [https], require: [description]}
items:
  - title: Quick links
    rules: {require: []}
    items:
      - A: http://a.example
"""
        assert _messages(load, source) == [
            (
                "error: items[0].items[0].url: scheme 'http' is not accepted; "
                "rules.schemes accepts https"
            )
        ]

    def test_the_closest_folder_wins_and_the_message_names_it(self, load: Load) -> None:
        source = """
rules: {schemes: [https]}
items:
  - title: Outer
    rules: {schemes: [ftp], require: [tags]}
    items:
      - A: https://a.example
      - title: Inner
        rules: {schemes: [http]}
        items:
          - B: ftp://b.example
  - C: https://c.example
"""
        assert _messages(load, source) == [
            (
                "error: items[0].items[0].url: scheme 'https' is not accepted; "
                "items[0].rules.schemes accepts ftp"
            ),
            (
                "error: items[0].items[1].items[0].url: scheme 'ftp' is not accepted; "
                "items[0].items[1].rules.schemes accepts http"
            ),
            (
                "error: items[0].items[0]: no tags, "
                "which items[0].rules.require asks for next to title and url"
            ),
            (
                "error: items[0].items[1].items[0]: no tags, "
                "which items[0].rules.require asks for next to title and url"
            ),
        ]

    def test_a_list_of_patterns_is_replaced_and_not_added_to(self, load: Load) -> None:
        source = """
rules: {allow_urls: [a.example], block_urls: [old.a.example]}
items:
  - title: Archive
    rules: {block_urls: [b.example]}
    items:
      - A: https://old.a.example
      - B: https://b.example
      - C: https://c.example
  - title: Anything
    rules: {allow_urls: [], block_urls: []}
    items:
      - D: https://d.example
"""
        assert _messages(load, source) == [
            "error: items[0].items[1].url: blocked by 'b.example' in items[0].rules.block_urls",
            "error: items[0].items[2].url: matches no pattern in rules.allow_urls",
        ]

    def test_a_rule_without_a_value_is_the_same_as_none(self, load: Load) -> None:
        """It is what YAML makes of a rule whose value someone removed."""
        source = """
rules: {schemes: [https]}
items:
  - title: Folder
    rules: {schemes: }
    items:
      - A: http://a.example
"""
        [message] = _messages(load, source)
        assert "rules.schemes accepts https" in message

    @pytest.mark.parametrize("rule", ["schemes: []", "colour: red"])
    def test_a_mistake_in_a_rule_is_found_at_the_folder(self, load: Load, rule: str) -> None:
        with pytest.raises(ValidationError) as caught:
            load(f"items:\n  - title: F\n    rules: {{{rule}}}\n    items: []\n")
        [issue] = caught.value.issues
        assert issue.path == f"items[0].rules.{rule.partition(':')[0]}"

    def test_an_unreadable_pattern_is_found_at_the_folder(self, load: Load) -> None:
        source = """
items:
  - title: Folder
    rules: {allow_urls: [a.example, /docs]}
    items:
      - A: https://a.example
"""
        [message] = _messages(load, source)
        assert message.startswith("error: items[0].rules.allow_urls[1]: can't read '/docs'")

    def test_a_rule_that_goes_back_to_the_default_survives_writing(self, load: Load) -> None:
        source = """
rules: {duplicates: allow, require: [tags]}
items:
  - title: Folder
    rules: {duplicates: error, require: []}
    items:
      - A: https://a.example
      - B: https://a.example
"""
        text = YamlFormat().write(load(source))
        assert check(load(text)) == check(load(source))
        assert len(check(load(text))) == 1, text


class TestDuplicatesInTwoFolders:
    """The more relaxed of the two folders decides, in whichever order they are."""

    @staticmethod
    def _levels(load: Load, first: str, second: str) -> list[str]:
        source = f"""
items:
  - title: First
    rules: {{{first}}}
    items:
      - A: https://a.example/x
  - title: Second
    rules: {{{second}}}
    items:
      - B: http://a.example/x
      - C: https://a.example/x
"""
        return [message.partition(".url")[0] for message in _messages(load, source)]

    @pytest.mark.parametrize("relaxed", ["warning", "allow"])
    def test_the_more_relaxed_folder_decides(self, load: Load, relaxed: str) -> None:
        expected = {"warning": ["warning: items[1].items[1]"], "allow": []}[relaxed]
        strict, loose = "duplicates: error", f"duplicates: {relaxed}"
        assert self._levels(load, strict, loose) == expected
        assert self._levels(load, loose, strict) == expected

    def test_a_difference_is_ignored_only_if_both_folders_ignore_it(self, load: Load) -> None:
        ignore = "duplicates_ignore: [http, www]"
        only_exact = ["error: items[1].items[1]"]
        assert self._levels(load, ignore, "duplicates_ignore: [www]") == only_exact
        assert self._levels(load, "duplicates_ignore: []", "") == only_exact
        assert self._levels(load, ignore, "duplicates_ignore: [http]") == [
            "error: items[1].items[0]",
            "error: items[1].items[1]",
        ]

    def test_a_strict_folder_is_only_about_what_is_in_it(self, load: Load) -> None:
        source = """
rules: {duplicates: warning}
items:
  - A: https://a.example
  - title: Strict
    rules: {duplicates: error}
    items:
      - B: https://a.example
      - C: https://a.example
"""
        assert _messages(load, source) == [
            "warning: items[1].items[0].url: duplicate of items[0]",
            "error: items[1].items[1].url: duplicate of items[1].items[0]",
        ]


LEVELS = ["error", "warning", "allow"]
FOLDERS = st.builds(
    Folder,
    title=st.just("Folder"),
    rules=st.builds(
        Rules,
        duplicates=st.sampled_from(LEVELS),
        duplicates_ignore=st.sets(st.sampled_from(["http", "www", "fragment"])).map(tuple),
    ),
    items=st.lists(
        st.builds(
            "{}://{}a.example/{}".format,
            st.sampled_from(["http", "https"]),
            st.sampled_from(["", "www."]),
            st.sampled_from(["", "#x"]),
        ).map(lambda url: Bookmark(title="Page", url=url)),
        min_size=1,
        max_size=3,
    ).map(tuple),
)


@given(st.lists(FOLDERS, max_size=3).map(tuple))
def test_the_fast_search_for_duplicates_finds_what_comparing_every_pair_does(
    folders: tuple[Folder, ...],
) -> None:
    written = [
        (f"items[{i}].items[{j}]", item.url, folder.rules)
        for i, folder in enumerate(folders)
        for j, item in enumerate(folder.items)
        if isinstance(item, Bookmark)
    ]
    expected: list[tuple[str, str, str]] = []
    for index, (path, url, rules) in enumerate(written):
        pairs: dict[str, str] = {}
        for earlier, other_url, other in written[:index]:
            ignore = {*rules.duplicates_ignore} & {*other.duplicates_ignore}
            if comparable_url(url, ignore) == comparable_url(other_url, ignore):
                level = max(rules.duplicates, other.duplicates, key=LEVELS.index)
                pairs.setdefault(level, earlier)
        strictest = [level for level in LEVELS[:2] if level in pairs]
        expected += [(f"{path}.url", level, pairs[level]) for level in strictest[:1]]
    issues = check(BookmarkFile(items=folders))
    found = [(i.path, str(i.severity), i.message.split()[2].rstrip(",")) for i in issues]
    assert found == expected


class TestIncludedFiles:
    """Only the file that is built has a say, for its own folders and what it includes there."""

    def test_rules_around_an_include_count_for_what_is_included(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        (tmp_path / "part.yaml").write_text("items:\n  - A: http://a.example\n", encoding="utf-8")
        source = tmp_path / "main.yaml"
        source.write_text(
            "items:\n  - title: Part\n    rules: {schemes: [https]}\n"
            "    items:\n      - include: part.yaml\n",
            encoding="utf-8",
        )
        assert main(["validate", str(source)]) == 1
        assert (
            "items[0].items[0].include: in part.yaml: items[0].url: scheme 'http' is not "
            "accepted; items[0].rules.schemes in the main file accepts https"
        ) in capsys.readouterr().err

    def test_an_included_file_cannot_relax_the_rules_of_the_main_file(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        part = tmp_path / "part.yaml"
        part.write_text(
            "items:\n  - title: Outer\n    items:\n      - title: Loose\n"
            "        rules: {schemes: [gopher]}\n        items:\n          - A: gopher://a.example\n",
            encoding="utf-8",
        )
        source = tmp_path / "main.yaml"
        source.write_text("items:\n  - include: part.yaml\n", encoding="utf-8")
        assert main(["validate", str(part)]) == 0
        assert main(["validate", str(source)]) == 1
        assert "scheme 'gopher' is not accepted" in capsys.readouterr().err
