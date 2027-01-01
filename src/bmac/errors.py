"""Exception hierarchy and the located issues that validation reports."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from enum import StrEnum


class Severity(StrEnum):
    """How serious an issue is. Errors fail the build, warnings do not."""

    ERROR = "error"
    WARNING = "warning"


@dataclass(frozen=True, slots=True)
class Issue:
    """A problem found in a bookmark file, located by a path such as ``items[1].url``."""

    path: str
    message: str
    severity: Severity = Severity.ERROR

    def __str__(self) -> str:
        """Format the issue as one line, the way the command line prints it."""
        location = self.path or "<root>"
        return f"{self.severity}: {location}: {self.message}"


OnSkip = Callable[[Issue], None]
"""Gets the problem of each bookmark that a reader leaves out."""


class BmacError(Exception):
    """Base class for every error that bmac raises, so catch this to catch them all."""


class FormatError(BmacError):
    """The text isn't valid YAML, TOML, JSON or bookmark HTML, or isn't UTF-8."""


class UnsupportedFormatError(BmacError):
    """bmac doesn't know the file extension, or an extra is missing.

    Writing TOML needs ``bmac[toml]``, and formatting YAML needs ``bmac[fmt]``.
    """


class OutputError(BmacError):
    """The output path cannot be written to safely."""


class ValidationError(BmacError):
    """The text can be read, but describes no valid bookmarks. ``issues`` says what is wrong."""

    def __init__(self, issues: Iterable[Issue]) -> None:
        """Keep the issues, and use them as the message too."""
        self.issues = tuple(issues)
        super().__init__("\n".join(str(issue) for issue in self.issues))
