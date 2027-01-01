"""The hooks that bmac offers work in another repository."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

# Only `just test` has it. The other environments install as little as possible.
pytest.importorskip("prek", reason="prek is not installed")

ROOT = Path(__file__).parents[2]
SOURCE = 'title: Team\nitems:\n  - Python: "https://docs.python.org"\n'
STALE = "An older build\n"

Hook = Callable[[str], "subprocess.CompletedProcess[str]"]


def _commit(repository: Path) -> None:
    git = ["git", "-C", str(repository), "-c", "user.name=x", "-c", "user.email=x@x"]
    for command in (
        ["init", "--quiet"],
        ["add", "."],
        ["-c", "commit.gpgSign=false", "commit", "--quiet", "--no-verify", "-m", "Start"],
    ):
        subprocess.run([*git, *command], check=True)


@pytest.fixture(scope="module")
def offered(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A repository with bmac as it is now, so that changes that are not committed count too."""
    repository = tmp_path_factory.mktemp("bmac")
    for name in ("pyproject.toml", "README.md", "LICENSE", ".pre-commit-hooks.yaml"):
        shutil.copy(ROOT / name, repository)
    ignored = shutil.ignore_patterns("__pycache__")
    shutil.copytree(ROOT / "src", repository / "src", ignore=ignored)
    _commit(repository)
    return repository


@pytest.fixture(scope="module")
def cache(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Where prek installs bmac, once for all tests in this file."""
    return tmp_path_factory.mktemp("prek")


@pytest.fixture
def hook(tmp_path: Path, offered: Path, cache: Path) -> Hook:
    """Run a hook in a repository with a bookmark file, an old build, and a file of its own."""
    (tmp_path / "bookmarks.yaml").write_text(SOURCE, encoding="utf-8", newline="\n")
    (tmp_path / "bookmarks.html").write_text(STALE, encoding="utf-8", newline="\n")
    (tmp_path / "other.yaml").write_text("not: bookmarks\n", encoding="utf-8", newline="\n")
    _commit(tmp_path)

    def run(name: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "prek", "try-repo", str(offered), name, "--all-files"],
            cwd=tmp_path,
            env={**os.environ, "PREK_HOME": str(cache)},
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding="utf-8",
            check=False,
        )

    return run


def test_validate_accepts_a_good_file_and_leaves_other_files_alone(hook: Hook) -> None:
    result = hook("bmac-validate")
    assert result.returncode == 0, result.stdout


def test_validate_stops_a_commit_with_a_mistake(hook: Hook, tmp_path: Path) -> None:
    (tmp_path / "bookmarks.yaml").write_text("items: [{titel: Python}]\n", encoding="utf-8")
    result = hook("bmac-validate")
    assert result.returncode == 1
    assert "bookmarks.yaml: error: items[0]" in result.stdout


def test_build_stops_once_so_that_the_new_html_can_be_added(hook: Hook, tmp_path: Path) -> None:
    first = hook("bmac-build")
    assert first.returncode == 1, first.stdout
    assert "https://docs.python.org" in (tmp_path / "bookmarks.html").read_text(encoding="utf-8")
    _commit(tmp_path)
    second = hook("bmac-build")
    assert second.returncode == 0, second.stdout


def test_check_says_how_to_update_the_html(hook: Hook, tmp_path: Path) -> None:
    result = hook("bmac-check")
    assert result.returncode == 1
    assert "run: bmac build bookmarks.yaml" in result.stdout
    assert (tmp_path / "bookmarks.html").read_text(encoding="utf-8") == STALE


def test_fmt_has_the_library_that_it_needs(hook: Hook, tmp_path: Path) -> None:
    source = tmp_path / "bookmarks.yaml"
    source.write_text(SOURCE.replace("  - ", "-     "), encoding="utf-8", newline="\n")
    _commit(tmp_path)
    result = hook("bmac-fmt")
    assert result.returncode == 1, result.stdout
    assert source.read_text(encoding="utf-8") == SOURCE
