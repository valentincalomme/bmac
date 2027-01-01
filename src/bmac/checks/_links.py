"""Live dead-link checking, done by the optional ``lychee`` program.

lychee is installed with ``pip install 'bmac[links]'``. bmac gives it the bookmarks as the
HTML that a build would write, so that it finds exactly the URLs of the bookmarks, also
those in included files. Its output and exit code are passed through unchanged.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from collections.abc import Iterable
from pathlib import Path

from bmac._files import read_file
from bmac.errors import BmacError
from bmac.formats._html_writer import HtmlWriter

_INSTALL_HINT = "dead-link checking needs the links extra: pip install 'bmac[links]'"


class MissingToolError(BmacError):
    """lychee isn't installed, which ``check_links`` needs."""


def lychee_executable() -> str:
    """Locate ``lychee``: next to the running Python first, then on ``PATH``."""
    beside_python = Path(sys.executable).parent
    found = shutil.which("lychee", path=str(beside_python)) or shutil.which("lychee")
    if found is None:
        raise MissingToolError(_INSTALL_HINT)
    return found


def check_links(paths: Iterable[Path]) -> int:
    """Run ``lychee`` on the bookmarks in the files and return its exit code (0 = all alive).

    Needs ``bmac[links]``.
    """
    html = "".join(HtmlWriter().write(read_file(path)) for path in paths)
    command = [lychee_executable(), "--default-extension", "html", "-"]
    return subprocess.run(command, input=html.encode(), check=False).returncode
