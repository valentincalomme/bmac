"""Using bmac from Python. The marked sections are shown in the docs."""

from __future__ import annotations

from pathlib import Path

import pytest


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
