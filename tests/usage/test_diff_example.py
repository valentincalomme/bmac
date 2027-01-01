"""The diff example in the docs prints exactly the documented changes."""

from __future__ import annotations

import pytest

from bmac.cli import main
from tests.conftest import Compare
from tests.usage.conftest import FILES


def test_diff_example_prints_the_documented_changes(
    capsys: pytest.CaptureFixture[str], compare: Compare
) -> None:
    old, new = FILES / "last-import.html", FILES / "bookmarks.yaml"
    assert main(["diff", str(old), str(new)]) == 1
    compare(FILES / "diff.txt", capsys.readouterr().out)
