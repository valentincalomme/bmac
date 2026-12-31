"""Gives the command reference what the command line interface knows about itself."""

import argparse
from functools import partial
from typing import TYPE_CHECKING

from bmac.cli import _parser

if TYPE_CHECKING:
    from zensical.extensions.macros import MacroEnv


def define_env(env: "MacroEnv") -> None:
    """Make ``options`` available. Zensical calls this for a page."""
    env.macro(options)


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
