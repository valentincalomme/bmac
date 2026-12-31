"""The hook and workflow examples in the docs use hooks and inputs that really exist."""

from __future__ import annotations

import re
from operator import itemgetter
from pathlib import Path
from typing import Any

import pytest
import yaml

from bmac.cli import main
from tests.usage.conftest import FILES

ROOT = Path(__file__).parents[2]


def _load(path: Path) -> Any:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def test_pre_commit_example_uses_published_hooks() -> None:
    published = {hook["id"] for hook in _load(ROOT / ".pre-commit-hooks.yaml")}
    text = (FILES / "pre-commit-config.yaml").read_text(encoding="utf-8")
    used = {line.split("id:")[1].strip() for line in text.splitlines() if "- id:" in line}
    assert used == {"bmac-build", "bmac-check", "bmac-validate"}
    assert used <= published


def test_workflow_example_uses_real_action_inputs() -> None:
    inputs = set(_load(ROOT / "action.yml")["inputs"])
    steps = _load(FILES / "workflow.yml")["jobs"]["bookmarks"]["steps"]
    [step] = [s for s in steps if s.get("uses", "").startswith("valentincalomme/bmac@")]
    assert set(step["with"]) <= inputs


@pytest.mark.parametrize("hook", _load(ROOT / ".pre-commit-hooks.yaml"), ids=itemgetter("id"))
def test_hooks_only_run_on_bookmark_files_by_default(hook: dict[str, Any]) -> None:
    """A repository has other YAML and TOML files too, which bmac would refuse."""
    names = ["bookmarks.yaml", "bookmarks.yml", "team/bookmarks.toml", "pyproject.toml", "ci.yml"]
    # Only YAML has a layout of its own that bmac takes care of
    expected = names[:2] if hook["id"] == "bmac-fmt" else names[:3]
    assert [name for name in names if re.search(hook["files"], name)] == expected


def test_a_bookmark_file_can_have_any_name(workdir: Path) -> None:
    """The example with another name points the hook at that file, and bmac accepts it."""
    [repo] = _load(FILES / "other-name-hook.yaml")["repos"]
    [hook] = repo["hooks"]
    assert re.search(hook["files"], "team-links.yml")
    (workdir / "bookmarks.yaml").rename("team-links.yml")
    assert main(["build", *hook["args"], "team-links.yml", "-o", "team-links.html"]) == 0
    assert "<H3>Team</H3>" in (workdir / "team-links.html").read_text(encoding="utf-8")
