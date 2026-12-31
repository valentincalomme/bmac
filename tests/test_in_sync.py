"""Facts that are written in more than one file.

Nobody should have to remember the other places. If a fact changes in one file, the test
fails and names the file that still has to follow.
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).parents[1]
DOCS = ROOT / "docs"
PROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]


def read(path: str) -> str:
    """The text of a file in the repository."""
    return (ROOT / path).read_text(encoding="utf-8")


class TestPythonVersions:
    """The classifiers in pyproject.toml say which versions of Python are supported."""

    supported = re.findall(r"Python :: (3\.\d+)", "\n".join(PROJECT["classifiers"]))
    oldest, newest = supported[0], supported[-1]

    def test_installers_accept_them(self) -> None:
        assert PROJECT["requires-python"] == f">={self.oldest}"

    def test_the_justfile_has_them(self) -> None:
        text = read("justfile")
        assert f'oldest := "{self.oldest}"' in text
        assert f'newest := "{self.newest}"' in text
        minor = int(self.newest.removeprefix("3."))
        assert f'upcoming := "3.{minor + 1}"' in text
        assert re.findall(r'\(test-on "([^"]+)"\)', text) == self.supported

    @pytest.mark.parametrize("workflow", ["ci", "full-tests"])
    def test_the_workflows_test_them(self, workflow: str) -> None:
        jobs = yaml.safe_load(read(f".github/workflows/{workflow}.yml"))["jobs"]
        assert jobs["test"]["strategy"]["matrix"]["python"] == self.supported

    def test_other_systems_test_the_oldest_and_newest(self) -> None:
        matrix = yaml.safe_load(read(".github/workflows/ci.yml"))["jobs"]["test"]["strategy"]
        assert matrix["matrix"]["include"] == [
            {"os": system, "python": version}
            for system in ("macos", "windows")
            for version in (self.oldest, self.newest)
        ]

    def test_the_documentation_names_them(self) -> None:
        assert f"You need Python {self.oldest} or later." in read("README.md")
        for page in ("docs/start/index.md", "docs/contributing/decisions.md"):
            assert f"{self.oldest} to {self.newest}" in read(page), page


class TestVersion:
    """`just release` sets the version in pyproject.toml, and in the examples."""

    @pytest.mark.parametrize(
        "path",
        [
            "README.md",
            "tests/usage/files/other-name-hook.yaml",
            "tests/usage/files/pre-commit-config.yaml",
            "tests/usage/files/workflow.yml",
        ],
    )
    def test_the_examples_use_it(self, path: str) -> None:
        used = re.findall(r"(?:rev: |valentincalomme/bmac@)v([\w.]+)", read(path))
        assert used, f"{path} uses no version"
        assert set(used) == {PROJECT["version"]}


class TestReadme:
    """GitHub and PyPI can't include files, so the README holds copies."""

    text = read("README.md")

    def test_shows_the_tested_example(self) -> None:
        example = read("tests/usage/files/bookmarks.yaml")
        assert f"```yaml\n{example}```" in self.text, "copy bookmarks.yaml to the README"

    def test_shows_tested_commands(self) -> None:
        tested = read("tests/usage/files/commands.sh").splitlines()
        shown = re.findall(r"^bmac .+$", self.text, flags=re.MULTILINE)
        assert shown, "the README shows no commands"
        assert [line for line in shown if line not in tested] == []

    def test_formats_in_a_hook_with_the_library_of_the_extra(self) -> None:
        [hook] = [
            h for h in yaml.safe_load(read(".pre-commit-hooks.yaml")) if h["id"] == "bmac-fmt"
        ]
        extras = tomllib.loads(read("pyproject.toml"))["project"]["optional-dependencies"]
        assert hook["additional_dependencies"] == extras["fmt"]

    def test_uses_hooks_and_inputs_that_exist(self) -> None:
        blocks = [
            yaml.safe_load(block)
            for block in re.findall(r"```yaml\n(.*?)```", self.text, flags=re.DOTALL)
        ]
        [hooks] = [b["repos"][0]["hooks"] for b in blocks if "repos" in b]
        [step] = [b[0] for b in blocks if isinstance(b, list)]
        existing = {hook["id"] for hook in yaml.safe_load(read(".pre-commit-hooks.yaml"))}
        assert {hook["id"] for hook in hooks} <= existing
        assert set(step["with"]) <= set(yaml.safe_load(read("action.yml"))["inputs"])

    def test_has_full_links_only(self) -> None:
        """Relative links work on GitHub, and break on PyPI."""
        links = re.findall(r"\]\(([^)]+)\)", self.text)
        assert [link for link in links if not link.startswith("https://")] == []

    def test_the_coverage_badge_finds_the_limit(self) -> None:
        """The badge asks shields.io for a value in a file on main."""
        assert "main%2F.config%2Fcoverage.toml&query=%24.report.fail_under&" in self.text
        assert tomllib.loads(read(".config/coverage.toml"))["report"]["fail_under"] == 100


class TestSite:
    """Zensical accepts these mistakes without a warning."""

    pages = sorted(path.relative_to(DOCS).as_posix() for path in DOCS.rglob("*.md"))

    def test_every_page_is_in_the_navigation(self) -> None:
        def paths(entry: Any) -> list[str]:
            if isinstance(entry, str):
                return [entry]
            children = entry.values() if isinstance(entry, dict) else entry
            return [path for child in children for path in paths(child)]

        nav = tomllib.loads(read("zensical.toml"))["project"]["nav"]
        assert sorted(paths(nav)) == self.pages

    @pytest.mark.parametrize("page", pages)
    def test_every_include_is_spelled_right(self, page: str) -> None:
        """A formatter once added spaces, and the page showed the include instead of the code."""
        lines = [line.strip() for line in read(f"docs/{page}").splitlines() if "--8" in line]
        assert [line for line in lines if not re.fullmatch(r'--8<-- "[^"]+"', line)] == []

    def test_every_example_of_the_library_is_shown(self) -> None:
        sections = re.findall(r"\[start:(\w+)\]", read("tests/usage/test_library.py"))
        page = read("docs/reference/python.md")
        assert sections, "test_library.py marks no sections"
        assert [s for s in sections if f"test_library.py:{s}" not in page] == []
