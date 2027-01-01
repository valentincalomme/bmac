"""Fixtures and settings for all tests."""

from __future__ import annotations

import os
from collections.abc import Callable
from pathlib import Path

import pytest
from hypothesis import settings

from bmac import BookmarkFile, YamlFormat

# A slow computer is not a bug, so no example has a time limit. In CI the examples are the
# same every time, so that a pull request only fails because of its own changes.
# `just explore` looks further, with new examples each time.
settings.register_profile("default", deadline=None)
settings.register_profile("ci", deadline=None, derandomize=True)
settings.register_profile("explore", deadline=None, max_examples=2000)
settings.load_profile("ci" if "CI" in os.environ else "default")

Load = Callable[[str], BookmarkFile]
Compare = Callable[[Path, str], None]


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--sync", action="store_true", help="write the real output to the examples")


@pytest.fixture
def compare(request: pytest.FixtureRequest) -> Compare:
    """Check that a file holds this text. `just sync` writes the text to the file instead."""

    def compare(path: Path, actual: str) -> None:
        if request.config.getoption("--sync"):
            path.write_text(actual, encoding="utf-8", newline="\n")
        assert actual == path.read_text(encoding="utf-8")

    return compare


@pytest.fixture
def load() -> Load:
    return YamlFormat().read
