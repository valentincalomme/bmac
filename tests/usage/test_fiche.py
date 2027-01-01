"""The guide that builds bookmarks from a fiche collection."""

from __future__ import annotations

import runpy
from pathlib import Path

import pytest

from bmac import Bookmark, Folder, HtmlReader

# Only `just test` has it. In the other environments, it would keep `just test-lowest` from
# trying the oldest Pydantic that bmac supports.
pytest.importorskip("fiche", reason="fiche is not installed")


def test_each_category_becomes_a_folder(workdir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(workdir / "fiche")
    monkeypatch.syspath_prepend(workdir / "fiche")
    runpy.run_path("build.py")
    built = HtmlReader().read(Path("bookmarks.html").read_text(encoding="utf-8"))
    python, documentation = built.items
    assert isinstance(python, Folder)
    assert isinstance(documentation, Folder)
    assert [folder.title for folder in (python, documentation)] == ["Python", "Documentation"]
    assert python.items == (
        Bookmark(title="Pydantic", url="https://docs.pydantic.dev/", tags=("validation",)),
        Folder(title="Tooling", items=(Bookmark(title="uv", url="https://docs.astral.sh/uv"),)),
    )
