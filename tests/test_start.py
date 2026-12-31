"""The ways to start bmac, apart from its commands."""

from __future__ import annotations

import importlib
import runpy
import sys

import pytest

from bmac.cli import main
from tests.test_in_sync import PROJECT


def test_version_is_the_one_that_is_installed(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as stopped:
        main(["--version"])
    assert stopped.value.code == 0
    assert capsys.readouterr().out == f"bmac {PROJECT['version']}\n"


def test_python_can_run_the_package(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sys, "argv", ["bmac", "--help"])
    monkeypatch.delitem(sys.modules, "bmac.__main__", raising=False)
    with pytest.raises(SystemExit) as stopped:
        runpy.run_module("bmac", run_name="__main__")
    assert stopped.value.code == 0
    assert capsys.readouterr().out.startswith("usage: bmac ")


def test_importing_every_module_runs_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    """Tools such as slimify import everything in a package."""
    monkeypatch.delitem(sys.modules, "bmac.__main__", raising=False)
    importlib.import_module("bmac.__main__")
