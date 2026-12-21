from __future__ import annotations

from collections.abc import Callable

import pytest

from bmac import BookmarkFile, YamlFormat

Load = Callable[[str], BookmarkFile]


@pytest.fixture
def load() -> Load:
    return YamlFormat().read
