"""Planning a build: where the output goes, what it contains, and whether it is current."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from bmac._transform import wrap_in_folder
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
    """
    root = root or model.root
    if root:
        model = wrap_in_folder(model, root)
    if output is None:
        output = source.parent / model.output if model.output else source.with_suffix(".html")
    return Target(output=output, content=HtmlWriter().write(model))
