"""Fail when a command or public name is missing from the docs."""

from __future__ import annotations

import argparse
from pathlib import Path

import bmac
from bmac.cli import _parser

DOCS = Path(__file__).parents[2] / "docs"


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


def test_every_public_name_is_in_the_python_reference() -> None:
    reference = (DOCS / "reference/python.md").read_text(encoding="utf-8")
    missing = [name for name in bmac.__all__ if f"`{name}`" not in reference]
    assert missing == []
