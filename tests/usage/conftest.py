"""Fixtures for the examples that the documentation shows."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

FILES = Path(__file__).parent / "files"


@pytest.fixture
def workdir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A scratch copy of tests/usage/files, made the current directory."""
    target = tmp_path / "work"
    shutil.copytree(FILES, target)
    # The commands in the docs make these, and convert refuses to replace a file
    (target / "bookmarks.html").unlink()
    (target / "imported.yaml").unlink()
    monkeypatch.chdir(target)
    return target
