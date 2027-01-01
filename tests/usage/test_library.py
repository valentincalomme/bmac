"""Using bmac from Python. The marked sections are shown in the docs."""

from __future__ import annotations

from pathlib import Path

import pytest

import bmac


def test_read_check_and_build(workdir: Path) -> None:
    # --8<-- [start:build]
    from pathlib import Path

    from bmac import Severity, check, read_file, write_file

    bookmarks = read_file(Path("bookmarks.yaml"))  # validates while reading
    issues = check(bookmarks)  # collection-wide rules: duplicates, schemes, ...
    if any(issue.severity is Severity.ERROR for issue in issues):
        raise SystemExit("\n".join(map(str, issues)))
    write_file(bookmarks, Path("bookmarks.html"))
    # --8<-- [end:build]
    assert (
        Path("bookmarks.html")
        .read_text(encoding="utf-8")
        .startswith("<!DOCTYPE NETSCAPE-Bookmark-file-1>")
    )


def test_build_a_collection_in_code() -> None:
    # --8<-- [start:model]
    from bmac import Bookmark, BookmarkFile, Folder, HtmlWriter, Separator, YamlFormat

    bookmarks = BookmarkFile(
        title="Generated",
        items=(
            Folder(
                title="Python",
                items=(
                    Bookmark(title="Pydantic", url="https://docs.pydantic.dev"),
                    Separator(),
                    Bookmark(title="Ruff", url="https://docs.astral.sh/ruff", tags=("lint",)),
                ),
            ),
        ),
    )
    html = HtmlWriter().write(bookmarks)
    yaml_text = YamlFormat().write(bookmarks)
    # --8<-- [end:model]
    assert '<A HREF="https://docs.pydantic.dev">Pydantic</A>' in html
    assert "- Pydantic: https://docs.pydantic.dev" in yaml_text


def test_models_are_immutable() -> None:
    # --8<-- [start:immutable]
    from bmac import Bookmark

    old = Bookmark(title="Docs", url="http://docs.example.org")
    new = old.model_copy(update={"url": "https://docs.example.org"})
    # --8<-- [end:immutable]
    assert new.url.startswith("https")
    with pytest.raises(Exception, match="frozen"):
        # ty already refuses this, and the test shows that Pydantic does too
        # ty: ignore[invalid-assignment]
        old.title = "changed"


def test_check_with_other_rules(workdir: Path) -> None:
    # --8<-- [start:rules]
    from pathlib import Path

    from bmac import Rules, check, read_file

    team = Rules(schemes=("https",), block_urls=("pypi.org",))
    bookmarks = read_file(Path("bookmarks.yaml"))
    issues = check(bookmarks.model_copy(update={"rules": team}))
    # --8<-- [end:rules]
    assert [issue.message for issue in issues] == ["blocked by 'pypi.org' in rules.block_urls"]


def test_import_a_browser_export(workdir: Path) -> None:
    # --8<-- [start:import]
    from pathlib import Path

    from bmac import read_file, write_file

    exported = read_file(Path("exported.html"))
    write_file(exported, Path("imported.yaml"), icons=False)  # keep dates, drop favicons
    # --8<-- [end:import]
    assert "Bookmarks bar" in Path("imported.yaml").read_text(encoding="utf-8")
    assert "data:image" not in Path("imported.yaml").read_text(encoding="utf-8")


def test_handle_invalid_files(workdir: Path, capsys: pytest.CaptureFixture[str]) -> None:
    # --8<-- [start:errors]
    from pathlib import Path

    from bmac import ValidationError, read_file

    try:
        read_file(Path("broken.yaml"))
    except ValidationError as error:
        for issue in error.issues:
            print(f"{issue.path}: {issue.message}")
    # --8<-- [end:errors]
    assert "items[0].url: URL 'docs.example.org' has no scheme" in (capsys.readouterr().out)


def test_skip_what_a_browser_exported_wrongly(
    workdir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # --8<-- [start:skip]
    from pathlib import Path

    from bmac import Issue, read_file

    skipped: list[Issue] = []
    bookmarks = read_file(Path("untidy-export.html"), on_skip=skipped.append)
    print(f"{len(bookmarks.items)} kept, {len(skipped)} skipped")
    # --8<-- [end:skip]
    assert capsys.readouterr().out == "1 kept, 1 skipped\n"


def test_compare_two_collections(workdir: Path) -> None:
    # --8<-- [start:diff]
    from pathlib import Path

    from bmac import ChangeKind, diff, read_file

    old = read_file(Path("last-import.html"))
    new = read_file(Path("bookmarks.yaml"))
    added = [change.title for change in diff(old, new) if change.kind is ChangeKind.ADDED]
    # --8<-- [end:diff]
    assert added == ["Python Package Index"]


def test_build_everything_in_one_folder(workdir: Path) -> None:
    # --8<-- [start:folder]
    from pathlib import Path

    from bmac import read_file, wrap_in_folder, write_file

    bookmarks = read_file(Path("bookmarks.yaml"))
    write_file(wrap_in_folder(bookmarks, "Team"), Path("bookmarks.html"))
    # --8<-- [end:folder]
    [team] = read_file(Path("bookmarks.html")).items
    assert isinstance(team, bmac.Folder)
    assert team.title == "Team"


def test_convert_text_without_a_file() -> None:
    # --8<-- [start:text]
    from bmac import JsonFormat, YamlFormat

    bookmarks = YamlFormat().read("items: [{uv: https://docs.astral.sh/uv}]")
    json_text = JsonFormat(icons=False, dates=False).write(bookmarks)
    # --8<-- [end:text]
    assert JsonFormat().read(json_text) == bookmarks


def test_choose_the_format_by_the_name_of_a_file() -> None:
    # --8<-- [start:by_name]
    from pathlib import Path

    from bmac import reader_for, writer_for

    bookmarks = reader_for(Path("team.yaml")).read("items: [{uv: https://docs.astral.sh/uv}]")
    html = writer_for(Path("team.html")).write(bookmarks)
    # --8<-- [end:by_name]
    assert 'HREF="https://docs.astral.sh/uv"' in html


def test_format_yaml_text() -> None:
    # --8<-- [start:format]
    from bmac import format_yaml

    text = format_yaml("items:\n    - Docs:   https://Example.org\n", urls=True)
    # --8<-- [end:format]
    assert text == "items:\n  - Docs: https://example.org/\n"


def test_name_the_format_of_a_file(workdir: Path) -> None:
    # --8<-- [start:chrome]
    from pathlib import Path

    from bmac import read_file

    bookmarks = read_file(Path("Bookmarks"), "chrome-json")
    # --8<-- [end:chrome]
    assert bookmarks.items


def test_check_links(workdir: Path) -> None:
    (workdir / "lychee.toml").write_text("offline = true\n", encoding="utf-8")
    # --8<-- [start:links]
    from pathlib import Path

    from bmac import check_links

    exit_code = check_links([Path("bookmarks.yaml")])  # 0 if every link answers
    # --8<-- [end:links]
    assert exit_code == 0
