"""Dead-link checking hands the bookmarks to lychee, here with a web server on this computer."""

from __future__ import annotations

import sys
import threading
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from bmac import MissingToolError, check_links
from bmac.cli import main


class _Site(BaseHTTPRequestHandler):
    """Has one page, ``/alive``, and keeps the paths that were asked for."""

    visited: list[str]

    def do_GET(self) -> None:
        self.visited.append(self.path)
        self.send_response(200 if self.path == "/alive" else 404)
        self.end_headers()

    def log_request(self, code: int | str = "-", size: int | str = "-") -> None:
        """Keep the output of the tests clean."""


@pytest.fixture
def site(monkeypatch: pytest.MonkeyPatch) -> Iterator[str]:
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    _Site.visited = []
    with ThreadingHTTPServer(("127.0.0.1", 0), _Site) as server:
        threading.Thread(target=server.serve_forever).start()
        yield f"http://127.0.0.1:{server.server_port}"
        server.shutdown()


def _source(tmp_path: Path, text: str, name: str = "bookmarks.yaml") -> Path:
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def test_links_that_answer_are_fine(tmp_path: Path, site: str) -> None:
    assert main(["links", str(_source(tmp_path, f"items:\n  - A: {site}/alive\n"))]) == 0
    assert set(_Site.visited) == {"/alive"}


def test_a_dead_link_fails_and_is_named(
    tmp_path: Path, site: str, capfd: pytest.CaptureFixture[str]
) -> None:
    source = _source(tmp_path, f"items:\n  - A: {site}/alive\n  - B: {site}/gone\n")
    assert main(["links", str(source)]) != 0
    assert f"{site}/gone" in capfd.readouterr().out


def test_every_source_and_included_file_is_checked(tmp_path: Path, site: str) -> None:
    """Only URLs of bookmarks count, and not others in the file, such as in a comment."""
    _source(tmp_path, f"items:\n  - A: {site}/included\n", name="part.yaml")
    one = _source(tmp_path, f"# {site}/comment\nitems:\n  - include: part.yaml\n", name="1.yaml")
    two = _source(tmp_path, f"items:\n  - B: {site}/second\n", name="2.yaml")
    assert check_links([one, two]) != 0
    assert set(_Site.visited) == {"/included", "/second"}


def test_invalid_sources_fail_before_checking(tmp_path: Path, site: str) -> None:
    source = _source(tmp_path, f"items:\n  - A: {site}/alive\n  - B: {site}/alive\n")
    assert main(["links", str(source)]) == 1
    assert _Site.visited == []


def test_missing_tool_explains_the_extra(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    source = _source(tmp_path, "items:\n  - A: https://a.example\n")
    monkeypatch.setattr(sys, "executable", str(tmp_path / "python"))
    monkeypatch.setenv("PATH", str(tmp_path))
    with pytest.raises(MissingToolError, match=r"bmac\[links\]"):
        check_links([source])
    assert main(["links", str(source)]) == 1
    assert "bmac[links]" in capsys.readouterr().err
