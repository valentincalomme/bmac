"""Command line interface. Argument parsing and printing only; the work is in the library."""

from __future__ import annotations

import argparse
import shlex
import subprocess
import sys
from collections.abc import Callable, Sequence
from dataclasses import replace
from importlib.metadata import version
from pathlib import Path

from bmac import (
    BmacError,
    Issue,
    Severity,
    check,
    check_links,
    diff,
    format_yaml,
    wrap_in_folder,
    write_file,
)
from bmac._build import (
    Status,
    Target,
    plan_build,
    refuse_overwriting,
    refuse_shared_outputs,
)
from bmac._files import INPUT_FORMATS, read_text, read_with_places
from bmac._format import is_yaml
from bmac._merge import merge
from bmac._places import Places, place_of
from bmac._skill import SKILL, write_skill
from bmac.errors import (
    FormatError,
    OnSkip,
    OutputError,
    UnsupportedFormatError,
    ValidationError,
)
from bmac.model import BookmarkFile, Folder


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bmac",
        description="Bookmarks as code.",
        # An agent that doesn't know bmac starts with --help, so this is how it finds the skill
        epilog="Documentation: https://valentincalomme.github.io/bmac/\n"
        f"Instructions for AI agents: {SKILL}",
        # The default one breaks a long path over two lines
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--version", action="version", version=f"bmac {version('bmac')}")
    commands = parser.add_subparsers(dest="command", required=True)

    build = commands.add_parser("build", help="validate source files and write browser HTML")
    _add_build_options(build)
    build.add_argument(
        "-n", "--dry-run", action="store_true", help="say what would be written, and write nothing"
    )

    up_to_date = commands.add_parser(
        "check", help="fail if a built HTML file is missing or out of date with its source"
    )
    _add_build_options(up_to_date)

    links = commands.add_parser(
        "links", help="check that every URL still answers (needs the links extra)"
    )
    links.add_argument("sources", nargs="+", type=Path, metavar="SOURCE")

    convert = commands.add_parser(
        "convert",
        help="convert between formats by extension, e.g. a browser export to YAML",
    )
    convert.add_argument("input", type=Path, help="e.g. exported.html")
    convert.add_argument(
        "--from",
        dest="input_format",
        choices=INPUT_FORMATS,
        metavar="FORMAT",
        help="the format of the input, if the extension doesn't say it: %(choices)s. "
        "chrome-json is Chrome's own Bookmarks file",
    )
    convert.add_argument("output", type=Path, help="e.g. bookmarks.yaml")
    convert.add_argument("--keep-icons", action="store_true", help="keep the icons in an export")
    convert.add_argument(
        "--strip-dates",
        action="store_true",
        help="leave out when bookmarks were added and changed",
    )
    convert.add_argument(
        "-f",
        "--force",
        action="store_true",
        help="replace the output if it already exists. Without it, convert stops, so that you "
        "don't lose edits",
    )
    convert.add_argument(
        "--on-error",
        choices=("fail", "skip"),
        default="fail",
        metavar="ACTION",
        help="what to do with invalid bookmarks in a browser export: fail lists them all and "
        "writes nothing, skip leaves them out with a warning. The default is %(default)s",
    )

    compare = commands.add_parser(
        "diff", help="list bookmarks added, removed, moved or retitled since an earlier file"
    )
    compare.add_argument("old", type=Path, help="earlier file, e.g. the HTML you last imported")
    compare.add_argument("source", type=Path, help="current source, e.g. bookmarks.yaml")
    compare.add_argument(
        "--root",
        metavar="TITLE",
        help="put the bookmarks in one folder before comparing, as build does. Wins over root "
        "in the file",
    )

    fmt = commands.add_parser(
        "fmt", help="rewrite YAML sources in a fixed layout (needs the fmt extra)"
    )
    fmt.add_argument("sources", nargs="+", type=Path, metavar="SOURCE")
    fmt.add_argument(
        "--check", action="store_true", help="fail if a file would change, and write nothing"
    )
    fmt.add_argument(
        "--urls",
        action="store_true",
        help="also write each URL as a browser does, such as https://example.org/ for "
        "https://Example.org:443",
    )

    commands.add_parser("skill", help="write instructions for AI agents to the current folder")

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
        metavar="FILE",
        help="where the HTML goes, if there is one bookmark file. Wins over output in the file. "
        "Without either, it goes next to the bookmark file",
    )
    command.add_argument(
        "--merge",
        action="store_true",
        help="put all bookmark files in one HTML file, in the order you name them. Needs "
        "--output, and leaves out the settings in the files",
    )
    command.add_argument(
        "--root",
        metavar="TITLE",
        help="put everything in one folder. Wins over root in the file",
    )


def _report(source: Path, issues: Sequence[Issue]) -> bool:
    """Print the issues of a file to stderr, and return whether any of them is an error."""
    for issue in issues:
        print(f"{source}: {issue}", file=sys.stderr)
    return any(issue.severity is Severity.ERROR for issue in issues)


def _load(
    source: Path, fmt: str | None = None, on_skip: OnSkip | None = None
) -> tuple[BookmarkFile, Places] | None:
    """Read a file and the places of its entries, or print what is wrong and return None."""
    try:
        return read_with_places(source, fmt, on_skip=on_skip)
    except ValidationError as exc:
        _report(source, exc.issues)
    except FormatError as exc:
        print(f"{source}: error: {exc}", file=sys.stderr)
    return None


def _load_checked(source: Path) -> tuple[BookmarkFile, Places] | None:
    loaded = _load(source)
    return None if loaded is None or _report(source, check(*loaded)) else loaded


def _warn_about_lost_toolbar(source: Path, model: BookmarkFile, places: Places, root: str) -> None:
    """Say so when the folder for the toolbar ends up inside ``root``, where it can't be one."""
    _report(
        source,
        [
            Issue(
                str(place_of((index,), places)),
                f"{item.title!r} won't be the toolbar, because it goes in the folder {root!r}",
                Severity.WARNING,
            )
            for index, item in enumerate(model.items)
            if isinstance(item, Folder) and item.toolbar
        ],
    )


def _merged_target(args: argparse.Namespace) -> list[Target] | None:
    """Plan one build from all sources, or return None if they are invalid."""
    for source in args.sources:
        refuse_overwriting(source, args.output)
    loaded = [(source, _load(source)) for source in args.sources]
    files = [(source, *result) for source, result in loaded if result is not None]
    if len(files) < len(loaded):
        return None
    model, places = merge(files)
    # The messages name the source themselves, so they start with what is being built
    if _report(args.output, check(model, places)):
        return None
    if args.root:
        _warn_about_lost_toolbar(args.output, model, places, args.root)
    return [plan_build(args.sources[0], model, output=args.output, root=args.root)]


def _targets(args: argparse.Namespace) -> list[Target] | None:
    """Plan every source's build, or return None if any source is invalid."""
    if args.merge:
        return _merged_target(args)
    targets: list[Target] = []
    valid = True
    for source in args.sources:
        loaded = _load_checked(source)
        if loaded is None:
            valid = False
            continue
        model, places = loaded
        if root := args.root or model.root:
            _warn_about_lost_toolbar(source, model, places, root)
        targets.append(plan_build(source, model, output=args.output, root=args.root))
    if not valid:
        return None
    refuse_shared_outputs(args.sources, targets)
    return targets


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


def _build_commands(args: argparse.Namespace) -> list[str]:
    """The command that brings each output up to date, with the options that check was given."""
    options = ["--output", str(args.output)] if args.output else []
    if args.root:
        options += ["--root", args.root]
    sources = [str(source) for source in args.sources]
    builds = [["--merge", *sources]] if args.merge else [[source] for source in sources]
    # Quotes keep a title or a path with spaces in one piece, and Windows only knows double ones
    join = subprocess.list2cmdline if sys.platform == "win32" else shlex.join
    return [join(["bmac", "build", *build, *options]) for build in builds]


def _check(args: argparse.Namespace) -> int:
    targets = _targets(args)
    if targets is None:
        return 1
    failed = False
    for command, target in zip(_build_commands(args), targets, strict=True):
        status = target.status()
        if status is Status.CURRENT:
            print(f"{target.output} is up to date")
        else:
            failed = True
            print(f"{target.output} is {status}; run: {command}", file=sys.stderr)
    return 1 if failed else 0


def _convert(args: argparse.Namespace) -> int:
    # Someone may have edited it by hand, and no format keeps the comments
    if args.output.exists() and not args.force:
        msg = f"{args.output} already exists; add --force to replace it"
        raise OutputError(msg)

    def report_skipped(issue: Issue) -> None:
        message = f"{issue.message} (skipped)"
        _report(args.input, [replace(issue, message=message, severity=Severity.WARNING)])

    on_skip = report_skipped if args.on_error == "skip" else None
    loaded = _load(args.input, args.input_format, on_skip)
    if loaded is None:
        return 1
    model, places = loaded
    write_file(model, args.output, icons=args.keep_icons, dates=not args.strip_dates)
    print(f"wrote {args.output}")
    issues = check(model, places)
    if issues:
        _report(args.input, issues)
        print("fix these before building, or relax the rules of the file", file=sys.stderr)
    return 0


def _links(args: argparse.Namespace) -> int:
    invalid = [source for source in args.sources if _load_checked(source) is None]
    if invalid:
        return 1
    return check_links(args.sources)


def _diff(args: argparse.Namespace) -> int:
    loaded_old, loaded_new = _load(args.old), _load(args.source)
    if loaded_old is None or loaded_new is None:
        return 1
    (old, _), (new, _) = loaded_old, loaded_new
    root = args.root or new.root
    if root:
        new = wrap_in_folder(new, root)
    changes = diff(old, new)
    for change in changes:
        print(change)
    if not changes:
        print("no changes")
    return 1 if changes else 0


def _fmt(args: argparse.Namespace) -> int:
    results: list[tuple[Path, str, str]] = []
    failed = False
    for source in args.sources:
        if not is_yaml(source):
            msg = f"{source} is not YAML; use a general formatter for TOML and JSON"
            raise UnsupportedFormatError(msg)
        try:
            text = read_text(source)
            results.append((source, text, format_yaml(text, urls=args.urls)))
        except FormatError as exc:
            print(f"{source}: error: {exc}", file=sys.stderr)
            failed = True
    if failed:
        return 1
    changed = [(source, new) for source, old, new in results if new != old]
    for source, new in changed:
        if args.check:
            command = "bmac fmt --urls" if args.urls else "bmac fmt"
            print(f"{source} would change; run: {command} {source}", file=sys.stderr)
        else:
            source.write_text(new, encoding="utf-8", newline="\n")
            print(f"formatted {source}")
    if not changed:
        print("nothing to format")
    return 1 if args.check and changed else 0


def _skill(_args: argparse.Namespace) -> int:
    for copy in write_skill(Path()):
        print(f"wrote {copy}")
    return 0


def _validate(args: argparse.Namespace) -> int:
    invalid = [source for source in args.sources if _load_checked(source) is None]
    for source in args.sources:
        if source not in invalid:
            print(f"{source} is valid")
    return 1 if invalid else 0


_HANDLERS: dict[str, Callable[[argparse.Namespace], int]] = {
    "build": _build,
    "check": _check,
    "convert": _convert,
    "diff": _diff,
    "fmt": _fmt,
    "links": _links,
    "skill": _skill,
    "validate": _validate,
}


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point for the ``bmac`` command."""
    parser = _parser()
    args = parser.parse_args(argv)
    sources = getattr(args, "sources", [])
    merging = getattr(args, "merge", False)
    if merging and args.output is None:
        parser.error("--merge needs --output, as no source is the main one")
    if len(sources) > 1 and getattr(args, "output", None) is not None and not merging:
        parser.error("--output works with one source only; add --merge to combine them")
    try:
        return _HANDLERS[args.command](args)
    except (BmacError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
