"""Command line interface. Argument parsing and printing only; the work is in the library."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from bmac import BmacError, Issue, Severity, check, read_file, wrap_in_folder, write_file
from bmac.model import BookmarkFile


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="bmac", description="Bookmarks as code.")
    commands = parser.add_subparsers(dest="command", required=True)

    build = commands.add_parser("build", help="validate a source file and write browser HTML")
    build.add_argument("source", type=Path, help="bookmark source, e.g. bookmarks.yaml")
    build.add_argument(
        "-o", "--output", type=Path, help="output file (default: next to the source, as .html)"
    )
    build.add_argument("--root", metavar="TITLE", help="wrap everything in one folder")

    validate = commands.add_parser("validate", help="check a source file without writing")
    validate.add_argument("source", type=Path)
    return parser


def _report(issues: Sequence[Issue]) -> bool:
    """Print issues to stderr and return whether any of them is an error."""
    for issue in issues:
        print(issue, file=sys.stderr)
    return any(issue.severity is Severity.ERROR for issue in issues)


def _load_checked(source: Path) -> BookmarkFile | None:
    model = read_file(source)
    return None if _report(check(model)) else model


def _build(args: argparse.Namespace) -> int:
    model = _load_checked(args.source)
    if model is None:
        return 1
    if args.root:
        model = wrap_in_folder(model, args.root)
    output: Path = args.output or args.source.with_suffix(".html")
    write_file(model, output)
    print(f"wrote {output}")
    return 0


def _validate(args: argparse.Namespace) -> int:
    if _load_checked(args.source) is None:
        return 1
    print(f"{args.source} is valid")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point for the ``bmac`` command."""
    args = _parser().parse_args(argv)
    handlers = {"build": _build, "validate": _validate}
    try:
        return handlers[args.command](args)
    except BmacError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
