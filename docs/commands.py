"""Gives the pages what the command line, the hooks, the action and the justfile know."""

import argparse
import json
import subprocess
from collections.abc import Mapping
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING

import yaml

from bmac.cli import _parser

if TYPE_CHECKING:
    from zensical.extensions.macros import MacroEnv

ROOT = Path(__file__).parent.parent


def define_env(env: "MacroEnv") -> None:
    """Make these available. Zensical calls this for a page."""
    env.macro(options)
    env.macro(hooks)
    env.macro(inputs)
    env.macro(recipes)


def options(name: str) -> str:
    """Write a table of the options of a command, with their help."""
    [commands] = [a for a in _parser()._actions if isinstance(a, argparse._SubParsersAction)]
    command = commands.choices[name]
    # Otherwise the terminal that builds the site decides on these
    command.formatter_class = partial(argparse.HelpFormatter, width=80)
    command.color = False
    formatter = command._get_formatter()
    rows = ["| Option | Meaning |", "| --- | --- |"]
    for action in command._get_optional_actions():
        if action.dest != "help":
            text = formatter._expand_help(action)
            usage = formatter._format_action_invocation(action)
            rows.append(f"| `{usage}` | {text[0].upper()}{text[1:]} |")
    return "\n".join(rows)


def hooks() -> str:
    """Write a table of the hooks for other repositories."""
    offered = yaml.safe_load((ROOT / ".pre-commit-hooks.yaml").read_text(encoding="utf-8"))
    rows = [f"| `{hook['id']}` | {hook['description']} |" for hook in offered]
    return "\n".join(["| Hook | What it does |", "| --- | --- |", *rows])


def inputs() -> str:
    """Write a table of the inputs of the action."""
    action = yaml.safe_load((ROOT / "action.yml").read_text(encoding="utf-8"))
    rows = ["| Input | Default | Meaning |", "| --- | --- | --- |"]
    for name, entry in action["inputs"].items():
        default = f"`{entry['default']}`" if entry["default"] else ""
        rows.append(f"| `{name}` | {default} | {entry['description']} |")
    return "\n".join(rows)


def recipes() -> str:
    """Write a table for each group of commands in the justfile, with their comments."""
    found = json.loads(_run_just("--dump", "--dump-format=json"))["recipes"]
    groups: dict[str, list[str]] = {}
    # The JSON is sorted by name, and the justfile starts with what people need first
    for name in _run_just("--summary", "--unsorted").split():
        recipe = found[name]
        needed = [
            parameter["name"].upper()
            for parameter in recipe["parameters"]
            if parameter["kind"] == "singular" and parameter["default"] is None
        ]
        row = f"| `{' '.join(['just', name, *needed])}` | {recipe['doc']} |"
        # An attribute without a value is only text
        attributes = [a for a in recipe["attributes"] if isinstance(a, Mapping)]
        for group in [a["group"] for a in attributes if "group" in a]:
            header = [f"| {group.capitalize()} | What it does |", "| --- | --- |"]
            groups.setdefault(group, header).append(row)
    return "\n\n".join("\n".join(rows) for rows in groups.values())


def _run_just(*arguments: str) -> str:
    result = subprocess.run(
        # The one that builds the site, wherever it is installed.
        # ruff: ignore[start-process-with-partial-path]
        ["just", *arguments],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        encoding="utf-8",
        check=True,
    )
    return result.stdout
