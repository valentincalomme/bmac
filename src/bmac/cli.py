"""Command line interface. Argument parsing and printing only; the work is in the library."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

from bmac import BmacError, Issue, Severity, check, read_file
from bmac._build import Status, Target, plan_build
from bmac.model import BookmarkFile


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="bmac", description="Bookmarks as code.")
    commands = parser.add_subparsers(dest="command", required=True)

    build = commands.add_parser("build", help="validate source files and write browser HTML")
    _add_build_options(build)
    build.add_argument(
        "-n", "--dry-run", action="store_true", help="show what would be written, write nothing"
    )

    up_to_date = commands.add_parser(
        "check", help="fail if a built HTML file is missing or out of date with its source"
    )
    _add_build_options(up_to_date)

    validate = commands.add_parser("validate", help="check source files without building")
    validate.add_argument("sources", nargs="+", type=Path, metavar="SOURCE")
    return parser


def _add_build_options(command: argparse.ArgumentParser) -> None:
    command.add_argument(
        "sources", nargs="+", type=Path, metavar="SOURCE", help="e.g. bookmarks.yaml"
    )
    command.add_argument(
        "-o",
        "--output",
        type=Path,
        help="output file; only with one source (default: the file's output setting, "
        "else next to the source as .html)",
    )
    command.add_argument("--root", metavar="TITLE", help="wrap everything in one folder")


def _report(issues: Sequence[Issue]) -> bool:
    """Print issues to stderr and return whether any of them is an error."""
    for issue in issues:
        print(issue, file=sys.stderr)
    return any(issue.severity is Severity.ERROR for issue in issues)


def _load_checked(source: Path) -> BookmarkFile | None:
    model = read_file(source)
    return None if _report(check(model)) else model


def _targets(args: argparse.Namespace) -> list[Target] | None:
    """Plan every source's build, or return None if any source is invalid."""
    targets: list[Target] = []
    valid = True
    for source in args.sources:
        model = _load_checked(source)
        if model is None:
            valid = False
            continue
        targets.append(plan_build(source, model, output=args.output, root=args.root))
    return targets if valid else None


def _build(args: argparse.Namespace) -> int:
    targets = _targets(args)
    if targets is None:
        return 1
    for target in targets:
        status = target.status()
        if status is Status.CURRENT:
            print(f"{target.output} is up to date")
        elif args.dry_run:
            print(f"would write {target.output} ({status})")
        else:
            target.write()
            print(f"wrote {target.output}")
    return 0


def _check(args: argparse.Namespace) -> int:
    targets = _targets(args)
    if targets is None:
        return 1
    failed = False
    for source, target in zip(args.sources, targets, strict=True):
        status = target.status()
        if status is Status.CURRENT:
            print(f"{target.output} is up to date")
        else:
            failed = True
            print(f"{target.output} is {status}; run: bmac build {source}", file=sys.stderr)
    return 1 if failed else 0


def _validate(args: argparse.Namespace) -> int:
    invalid = [source for source in args.sources if _load_checked(source) is None]
    for source in args.sources:
        if source not in invalid:
            print(f"{source} is valid")
    return 1 if invalid else 0


_HANDLERS: dict[str, Callable[[argparse.Namespace], int]] = {
    "build": _build,
    "check": _check,
    "validate": _validate,
}


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point for the ``bmac`` command."""
    parser = _parser()
    args = parser.parse_args(argv)
    if getattr(args, "output", None) is not None and len(args.sources) > 1:
        parser.error("--output works with one source only")
    try:
        return _HANDLERS[args.command](args)
    except (BmacError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
