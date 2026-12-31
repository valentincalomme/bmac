"""Planning a build: where the output goes, what it contains, and whether it is current."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from bmac._transform import wrap_in_folder
from bmac.errors import OutputError
from bmac.formats._html_writer import HtmlWriter
from bmac.model import BookmarkFile


class Status(StrEnum):
    """How an output file on disk compares with what a build would write."""

    CURRENT = "up to date"
    STALE = "out of date"
    MISSING = "missing"


@dataclass(frozen=True, slots=True)
class Target:
    """The file a build would write, and its exact content."""

    output: Path
    content: str

    def status(self) -> Status:
        """Compare the planned content with the file on disk, byte for byte."""
        if not self.output.is_file():
            return Status.MISSING
        current = self.output.read_bytes()
        return Status.CURRENT if current == self.content.encode("utf-8") else Status.STALE

    def write(self) -> None:
        """Write the planned content, creating parent folders as needed."""
        self.output.parent.mkdir(parents=True, exist_ok=True)
        self.output.write_text(self.content, encoding="utf-8", newline="\n")


def _same_file(source: Path, output: Path) -> bool:
    """Whether both paths lead to one existing file, however each is spelled or linked."""
    return source.exists() and output.exists() and source.samefile(output)


def refuse_overwriting(source: Path, output: Path) -> None:
    """Raise ``OutputError`` if the output is the source itself, which a build would destroy."""
    if _same_file(source, output):
        msg = f"building {source} would overwrite it; choose another file with --output"
        raise OutputError(msg)


def plan_build(
    source: Path,
    model: BookmarkFile,
    *,
    output: Path | None = None,
    root: str | None = None,
) -> Target:
    """Decide what building ``model``, read from ``source``, would write and where.

    Arguments win over the file's own settings. Without either, the output is the
    source path with an ``.html`` extension and nothing is wrapped.

    Raises ``OutputError`` if the output is the source itself, which a build would destroy.
    """
    root = root or model.root
    if root:
        model = wrap_in_folder(model, root)
    if output is None:
        output = source.parent / model.output if model.output else source.with_suffix(".html")
    refuse_overwriting(source, output)
    return Target(output=output, content=HtmlWriter().write(model))


def refuse_shared_outputs(sources: Iterable[Path], targets: Iterable[Target]) -> None:
    """Raise ``OutputError`` if two sources have the same output, as only the last would survive."""
    written: dict[Path, Path] = {}
    for source, target in zip(sources, targets, strict=True):
        first = written.setdefault(target.output.resolve(), source)
        if first is not source:
            msg = f"{first} and {source} would both write {target.output}; build one elsewhere"
            raise OutputError(msg)
