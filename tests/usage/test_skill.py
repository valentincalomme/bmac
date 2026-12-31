"""The skill that comes with bmac tells agents only what is true.

An agent follows it without checking, so a wrong command or key there costs more than in a page
that a person reads.
"""

from __future__ import annotations

import re
import shlex
from pathlib import Path

import pytest
import yaml

import bmac
from bmac._skill import SKILL
from bmac.cli import main
from tests.usage.conftest import FILES
from tests.usage.test_docs_coverage import DOCS, _commands

TEXT = SKILL.read_text(encoding="utf-8")
SITE = "https://valentincalomme.github.io/bmac/"


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """An empty folder, made the current directory."""
    monkeypatch.chdir(tmp_path)


class TestAgentsCanFindIt:
    """Tools look for skills in a fixed place, and skip one that breaks the rules of the format."""

    def test_is_where_tools_look_in_a_package(self) -> None:
        """See https://library-skills.io/create/."""
        package = Path(bmac.__file__).parent
        assert package / ".agents/skills/bmac/SKILL.md" == SKILL

    def test_follows_the_format(self) -> None:
        """See https://agentskills.io/specification."""
        _, header, _ = TEXT.split("---\n", maxsplit=2)
        fields = yaml.safe_load(header)
        assert fields.keys() == {"name", "description"}
        assert fields["name"] == SKILL.parent.name
        assert len(fields["description"]) <= 1024

    def test_help_says_where_it_is(self, capsys: pytest.CaptureFixture[str]) -> None:
        """Most people install bmac as a tool, where nothing looks for skills."""
        with pytest.raises(SystemExit):
            main(["--help"])
        assert str(SKILL) in capsys.readouterr().out.splitlines()[-1]


@pytest.mark.usefixtures("project")
class TestWritingItToAProject:
    """`bmac skill` puts it where agents look, for people who don't have bmac in the project."""

    copies = (".agents/skills/bmac/SKILL.md", ".claude/skills/bmac/SKILL.md")

    def test_writes_the_skill_of_this_version(self) -> None:
        assert main(["skill"]) == 0
        assert [Path(copy).read_text(encoding="utf-8") for copy in self.copies] == [TEXT, TEXT]

    def test_replaces_what_an_earlier_version_wrote(self) -> None:
        main(["skill"])
        Path(self.copies[0]).write_text(f"{TEXT}Old advice", encoding="utf-8")
        assert main(["skill"]) == 0
        assert Path(self.copies[0]).read_text(encoding="utf-8") == TEXT

    def test_leaves_a_skill_of_your_own_alone(self, capsys: pytest.CaptureFixture[str]) -> None:
        """Nothing is written at all, so that the two folders never disagree."""
        own = Path(self.copies[1])
        own.parent.mkdir(parents=True)
        own.write_text("My own advice", encoding="utf-8")
        assert main(["skill"]) == 1
        assert "was not written by this command" in capsys.readouterr().err
        assert own.read_text(encoding="utf-8") == "My own advice"
        assert not Path(self.copies[0]).exists()

    @pytest.mark.parametrize("linked", ["bmac", "bmac/SKILL.md"])
    @pytest.mark.parametrize("folder", [".agents/skills", ".claude/skills"])
    def test_never_writes_through_a_link(
        self, folder: str, linked: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Library Skills links to the installed package, which may be another version."""
        installed = tmp_path / "site-packages" / "bmac"
        installed.mkdir(parents=True)
        original = f"{TEXT}Of another version"
        (installed / "SKILL.md").write_text(original, encoding="utf-8")
        link = Path(folder, linked)
        link.parent.mkdir(parents=True)
        target = installed if linked == "bmac" else installed / "SKILL.md"
        link.symlink_to(target, target_is_directory=target.is_dir())

        assert main(["skill"]) == 1
        assert "is a link" in capsys.readouterr().err
        assert (installed / "SKILL.md").read_text(encoding="utf-8") == original
        copies = [Path(copy) for copy in self.copies]
        assert [c for c in copies if c.exists() and not c.is_relative_to(folder)] == []


class TestWhatItSaysIsTrue:
    """Everything that an agent could copy from it works."""

    def test_the_example_is_valid(self, tmp_path: Path) -> None:
        [example] = re.findall(r"```yaml\n(.*?)```", TEXT, flags=re.DOTALL)
        source = tmp_path / "bookmarks.yaml"
        source.write_text(example, encoding="utf-8")
        assert main(["validate", str(source)]) == 0

    def test_names_every_command(self) -> None:
        assert sorted(re.findall(r"^\| `bmac (\w+)", TEXT, flags=re.MULTILINE)) == _commands()

    def test_the_commands_work_in_order(self, workdir: Path) -> None:
        (workdir / "lychee.toml").write_text("offline = true\n")
        for line in re.findall(r"^\| `bmac ([^`]+)`", TEXT, flags=re.MULTILINE):
            something_changed = line.startswith("diff")
            assert main(shlex.split(line)) == int(something_changed), line

    def test_the_message_is_a_real_one(self) -> None:
        [message] = re.findall(r"`bookmarks\.yaml: (error: [^`]+)`", TEXT)
        assert message in (FILES / "invalid.txt").read_text(encoding="utf-8")

    def test_links_to_pages_that_exist(self) -> None:
        pages = re.findall(rf"\({re.escape(SITE)}([^)]+)/\)", TEXT)
        assert pages, "the skill links to no pages"
        assert [page for page in pages if not (DOCS / f"{page}.md").is_file()] == []
