"""The CLI wires files to the library and reports failures with exit codes."""

from __future__ import annotations

import shlex
from pathlib import Path

import pytest

from bmac.cli import main


def _write(tmp_path: Path, text: str, name: str = "bookmarks.yaml") -> Path:
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def test_build_writes_html_next_to_the_source(tmp_path: Path) -> None:
    source = _write(tmp_path, "items:\n  - A: https://a.example\n")
    assert main(["build", str(source)]) == 0
    assert 'HREF="https://a.example"' in (tmp_path / "bookmarks.html").read_text(encoding="utf-8")


def test_build_with_output_and_root(tmp_path: Path) -> None:
    source = _write(tmp_path, "items:\n  - A: https://a.example\n")
    output = tmp_path / "out" / "b.html"
    assert main(["build", str(source), "-o", str(output), "--root", "Team"]) == 0
    assert "<H3>Team</H3>" in output.read_text(encoding="utf-8")


def test_build_fails_on_errors_and_writes_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = _write(tmp_path, "items:\n  - A: https://a.example\n  - B: https://a.example\n")
    assert main(["build", str(source)]) == 1
    assert not (tmp_path / "bookmarks.html").exists()
    assert "items[1].url: duplicate of items[0]" in capsys.readouterr().err


def test_validate_passes_with_warnings(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = _write(tmp_path, "items:\n  - A: 'javascript:void(0)'\n")
    assert main(["validate", str(source)]) == 0
    assert "warning: items[0].url" in capsys.readouterr().err


def test_shape_errors_exit_non_zero(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = _write(tmp_path, "items:\n  - nope\n")
    assert main(["validate", str(source)]) == 1
    assert "items[0]" in capsys.readouterr().err


def test_unsupported_extension(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = _write(tmp_path, "{}", name="bookmarks.txt")
    assert main(["validate", str(source)]) == 1
    assert "supported extensions" in capsys.readouterr().err


def test_missing_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["validate", str(tmp_path / "missing.yaml")]) == 1
    assert "error:" in capsys.readouterr().err


def test_output_setting_is_relative_to_the_source(tmp_path: Path) -> None:
    source = _write(tmp_path, "output: site/links.html\nitems:\n  - A: https://a.example\n")
    assert main(["build", str(source)]) == 0
    assert (tmp_path / "site" / "links.html").is_file()


def test_output_argument_wins_over_the_setting(tmp_path: Path) -> None:
    source = _write(tmp_path, "output: ignored.html\nitems:\n  - A: https://a.example\n")
    assert main(["build", str(source), "-o", str(tmp_path / "chosen.html")]) == 0
    assert (tmp_path / "chosen.html").is_file()
    assert not (tmp_path / "ignored.html").exists()


def test_root_setting_wraps_and_argument_wins(tmp_path: Path) -> None:
    source = _write(tmp_path, "root: From file\nitems:\n  - A: https://a.example\n")
    assert main(["build", str(source)]) == 0
    assert "<H3>From file</H3>" in (tmp_path / "bookmarks.html").read_text(encoding="utf-8")
    assert main(["build", str(source), "--root", "From flag"]) == 0
    assert "<H3>From flag</H3>" in (tmp_path / "bookmarks.html").read_text(encoding="utf-8")


def test_dry_run_writes_nothing(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = _write(tmp_path, "items:\n  - A: https://a.example\n")
    assert main(["build", "--dry-run", str(source)]) == 0
    assert not (tmp_path / "bookmarks.html").exists()
    assert "would write" in capsys.readouterr().out


def test_dry_run_still_fails_on_invalid_sources(tmp_path: Path) -> None:
    source = _write(tmp_path, "items:\n  - nope\n")
    assert main(["build", "--dry-run", str(source)]) == 1


def test_check_reports_missing_stale_and_current(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = _write(tmp_path, "items:\n  - A: https://a.example\n")
    assert main(["check", str(source)]) == 1
    assert "missing" in capsys.readouterr().err

    assert main(["build", str(source)]) == 0
    assert main(["check", str(source)]) == 0

    _write(tmp_path, "items:\n  - B: https://b.example\n")
    assert main(["check", str(source)]) == 1
    assert "out of date; run: bmac build" in capsys.readouterr().err


@pytest.mark.parametrize(
    ("options", "command"),
    [
        pytest.param([], "bookmarks.yaml", id="no options"),
        pytest.param(["-o", "a.html"], "bookmarks.yaml --output a.html", id="output"),
        pytest.param(["--root", "Our links"], "bookmarks.yaml --root 'Our links'", id="root"),
        pytest.param(
            ["--merge", "-o", "a.html", "--root", "Team"],
            "--merge bookmarks.yaml --output a.html --root Team",
            id="merged",
        ),
    ],
)
def test_the_command_that_check_suggests_works(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    options: list[str],
    command: str,
) -> None:
    """Without the same options, it would write another file and check would still fail."""
    monkeypatch.chdir(tmp_path)
    _write(tmp_path, "items:\n  - A: https://a.example\n")
    check = ["check", "bookmarks.yaml", *options]
    assert main(check) == 1
    suggested = shlex.split(capsys.readouterr().err.strip().partition("run: ")[2])
    assert suggested == shlex.split(f"bmac build {command}")
    assert main(suggested[1:]) == 0
    assert main(check) == 0


def test_build_leaves_a_current_file_untouched(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = _write(tmp_path, "items:\n  - A: https://a.example\n")
    main(["build", str(source)])
    capsys.readouterr()
    main(["build", str(source)])
    assert "up to date" in capsys.readouterr().out


def test_many_sources_at_once(tmp_path: Path) -> None:
    first = _write(tmp_path, "items:\n  - A: https://a.example\n", name="a.yaml")
    second = _write(tmp_path, "items:\n  - B: https://b.example\n", name="b.yaml")
    assert main(["build", str(first), str(second)]) == 0
    assert main(["check", str(first), str(second)]) == 0
    assert main(["validate", str(first), str(second)]) == 0


def test_output_with_many_sources_is_rejected(tmp_path: Path) -> None:
    first = _write(tmp_path, "items: []\n", name="a.yaml")
    second = _write(tmp_path, "items: []\n", name="b.yaml")
    with pytest.raises(SystemExit):
        main(["build", str(first), str(second), "-o", str(tmp_path / "x.html")])


FIXTURES = Path(__file__).parent / "fixtures"


def test_convert_export_to_yaml_and_build_back(tmp_path: Path) -> None:
    source = tmp_path / "bookmarks.yaml"
    assert main(["convert", str(FIXTURES / "chrome.html"), str(source)]) == 0
    text = source.read_text(encoding="utf-8")
    assert "Bookmarks bar" in text
    assert "data:image" not in text  # icons dropped by default
    assert "add_date" in text
    assert main(["build", str(source)]) == 0


def test_convert_flags(tmp_path: Path) -> None:
    out = tmp_path / "b.json"
    args = ["convert", str(FIXTURES / "chrome.html"), str(out), "--keep-icons", "--strip-dates"]
    assert main(args) == 0
    text = out.read_text(encoding="utf-8")
    assert "data:image" in text
    assert "add_date" not in text


def test_convert_reports_issues_without_failing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    out = tmp_path / "b.yaml"
    assert main(["convert", str(FIXTURES / "firefox.html"), str(out)]) == 0
    assert "warning: items[3].items[0].url: bookmarklet" in capsys.readouterr().err


def test_toml_source_builds(tmp_path: Path) -> None:
    source = _write(tmp_path, 'items = [{ A = "https://a.example" }]\n', name="bookmarks.toml")
    assert main(["build", str(source)]) == 0
    assert 'HREF="https://a.example"' in (tmp_path / "bookmarks.html").read_text(encoding="utf-8")


def test_convert_export_to_toml(tmp_path: Path) -> None:
    out = tmp_path / "bookmarks.toml"
    assert main(["convert", str(FIXTURES / "firefox.html"), str(out)]) == 0
    assert main(["build", str(out), "-o", str(tmp_path / "again.html")]) == 0
    assert "Bookmarks Toolbar" in out.read_text(encoding="utf-8")


def test_diff_exit_codes(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = _write(tmp_path, "items:\n  - A: https://a.example\n")
    assert main(["build", str(source)]) == 0
    capsys.readouterr()
    assert main(["diff", str(tmp_path / "bookmarks.html"), str(source)]) == 0
    assert capsys.readouterr().out == "no changes\n"
    _write(tmp_path, "items:\n  - A: https://a.example\n  - B: https://b.example\n")
    assert main(["diff", str(tmp_path / "bookmarks.html"), str(source)]) == 1
    assert "+ (top level): B <https://b.example>" in capsys.readouterr().out


def test_diff_applies_the_root_like_build(tmp_path: Path) -> None:
    source = _write(tmp_path, "root: Team\nitems:\n  - A: https://a.example\n")
    assert main(["build", str(source)]) == 0
    assert main(["diff", str(tmp_path / "bookmarks.html"), str(source)]) == 0
    assert main(["diff", str(tmp_path / "bookmarks.html"), str(source), "--root", "Other"]) == 1


@pytest.mark.parametrize("command", ["check", "links"])
def test_an_invalid_source_fails_every_command_that_reads_it(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], command: str
) -> None:
    source = _write(tmp_path, "items:\n  - A: https://a.example\n  - B: https://a.example\n")
    assert main([command, str(source)]) == 1
    assert "items[1].url: duplicate of items[0]" in capsys.readouterr().err


def test_convert_only_replaces_a_file_when_asked(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The file may hold edits and comments that a new conversion would lose."""
    out = _write(tmp_path, "# My notes\nitems: []\n")
    command = ["convert", str(FIXTURES / "chrome.html"), str(out)]
    assert main(command) == 1
    assert "add --force to replace it" in capsys.readouterr().err
    assert out.read_text(encoding="utf-8").startswith("# My notes")
    assert main([*command, "--force"]) == 0
    assert "Bookmarks bar" in out.read_text(encoding="utf-8")


def test_a_root_folder_takes_the_toolbar_away_with_a_warning(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Bmac has to accept what it builds itself, and the author should know what changed."""
    source = _write(
        tmp_path, "items:\n  - {title: Bar, toolbar: true, items: [{A: 'https://a.example'}]}\n"
    )
    assert main(["build", str(source), "--root", "Team"]) == 0
    assert "warning: items[0]: 'Bar' won't be the toolbar" in capsys.readouterr().err
    assert main(["validate", str(tmp_path / "bookmarks.html")]) == 0
