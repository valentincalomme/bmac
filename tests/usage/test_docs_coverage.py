"""Fail when a command, rule or public name is missing from the docs."""

from __future__ import annotations

import argparse
import inspect
from pathlib import Path

import pytest
import yaml
from pydantic import BaseModel

import bmac
from bmac._files import INPUT_FORMATS
from bmac.cli import _parser
from bmac.model import RESERVED_ATTRS

ROOT = Path(__file__).parents[2]
DOCS = ROOT / "docs"
RULE_PAGES = ("reference/format.md", "guides/rules.md")


def _commands() -> list[str]:
    [subparsers] = [a for a in _parser()._actions if isinstance(a, argparse._SubParsersAction)]
    return sorted(subparsers.choices)


def test_every_command_has_a_section() -> None:
    cli = (DOCS / "reference/commands.md").read_text(encoding="utf-8")
    missing = [name for name in _commands() if f"\n## {name}\n" not in cli]
    assert missing == []


def test_every_command_with_options_shows_them() -> None:
    """Where one takes the same options as another, a sentence says so."""
    cli = (DOCS / "reference/commands.md").read_text(encoding="utf-8")
    same_as_build = {"check"}
    [subparsers] = [a for a in _parser()._actions if isinstance(a, argparse._SubParsersAction)]
    missing = [
        name
        for name, command in subparsers.choices.items()
        if len(command._get_optional_actions()) > 1
        and name not in same_as_build
        and f'{{{{ options("{name}") }}}}' not in cli
    ]
    assert missing == []


def test_every_rule_is_in_the_reference_and_the_guide() -> None:
    pages = {name: (DOCS / name).read_text(encoding="utf-8") for name in RULE_PAGES}
    missing = [
        f"{rule} in {name}"
        for rule in bmac.Rules.model_fields
        for name, text in pages.items()
        if f"`{rule}`" not in text
    ]
    assert missing == []


def test_every_public_function_has_an_example() -> None:
    """The reference lists every name by itself."""
    examples = (ROOT / "tests/usage/test_library.py").read_text(encoding="utf-8")
    functions = [name for name in bmac.__all__ if inspect.isfunction(getattr(bmac, name))]
    assert "read_file" in functions
    assert [name for name in functions if f"{name}(" not in examples] == []


@pytest.mark.parametrize("model", [bmac.BookmarkFile, bmac.Folder, bmac.Bookmark])
def test_every_key_of_a_file_is_in_the_reference(model: type[BaseModel]) -> None:
    reference = (DOCS / "reference/format.md").read_text(encoding="utf-8")
    assert [key for key in model.model_fields if f"`{key}`" not in reference] == []


def test_every_attribute_with_a_key_of_its_own_is_in_the_reference() -> None:
    reference = (DOCS / "reference/format.md").read_text(encoding="utf-8")
    assert [name for name in sorted(RESERVED_ATTRS) if f"`{name}`" not in reference] == []


def test_every_input_format_is_in_the_import_guide_or_the_file_format() -> None:
    pages = ("reference/format.md", "guides/importing.md")
    text = "".join((DOCS / page).read_text(encoding="utf-8") for page in pages).lower()
    assert [name for name in INPUT_FORMATS if name not in text] == []


def test_every_hook_and_input_of_the_action_has_a_description() -> None:
    """The guide shows these."""
    hooks = yaml.safe_load((ROOT / ".pre-commit-hooks.yaml").read_text(encoding="utf-8"))
    action = yaml.safe_load((ROOT / "action.yml").read_text(encoding="utf-8"))
    described = {hook["id"]: hook for hook in hooks} | action["inputs"]
    assert [name for name, entry in described.items() if not entry.get("description")] == []
