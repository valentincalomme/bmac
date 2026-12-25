"""The hook and workflow examples in the docs use hooks and inputs that really exist."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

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
