from __future__ import annotations

from collections.abc import Callable

import pytest
from hypothesis import settings

from bmac import BookmarkFile, YamlFormat

settings.register_profile("thorough", max_examples=2000)

Load = Callable[[str], BookmarkFile]


@pytest.fixture
def load() -> Load:
    return YamlFormat().read
