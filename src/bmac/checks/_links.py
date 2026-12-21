"""Live dead-link checking, delegated to the optional ``deadlink`` tool.

``deadlink`` is a separate command line program, installed with
``pip install 'bmac[links]'``. bmac finds it, hands it the source files, and passes its
output and exit code through unchanged.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

from bmac.errors import BmacError

_INSTALL_HINT = "dead-link checking needs the links extra: pip install 'bmac[links]'"


class MissingToolError(BmacError):
    """An optional external tool that a command needs is not installed."""


def deadlink_executable() -> str:
    """Locate ``deadlink``: next to the running Python first, then on ``PATH``."""
    beside_python = Path(sys.executable).parent
    found = shutil.which("deadlink", path=str(beside_python)) or shutil.which("deadlink")
    if found is None:
        raise MissingToolError(_INSTALL_HINT)
    return found


def check_links(paths: Sequence[Path]) -> int:
    """Run ``deadlink check`` on the given files and return its exit code (0 = all alive)."""
    command = [deadlink_executable(), "check", *(str(path) for path in paths)]
    return subprocess.run(command, check=False).returncode
