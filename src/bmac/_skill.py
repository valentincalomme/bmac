"""Instructions for AI agents, in the Agent Skills format."""

from __future__ import annotations

from pathlib import Path

from bmac.errors import OutputError

# Tools that collect the skills of installed packages look in this folder of each package
SKILL = Path(__file__).parent / ".agents" / "skills" / "bmac" / "SKILL.md"
# Several agents share the first folder, and Claude Code reads the second
FOLDERS = (".agents/skills", ".claude/skills")
# A comment in the skill, by which we recognize a copy that we may replace
MARK = "<!-- Written by `bmac skill`."


def write_skill(project: Path) -> list[Path]:
    """Copy the skill to each folder of a project where agents look, and return the copies."""
    text = SKILL.read_text(encoding="utf-8")
    copies = [project / folder / "bmac" / "SKILL.md" for folder in FOLDERS]
    for copy in copies:
        # Library Skills links to the installed package, so writing here would change that
        for link in (copy.parent, copy):
            if link.is_symlink():
                msg = f"{link} is a link, so nothing was changed; remove it to get a copy"
                raise OutputError(msg)
        if copy.exists() and MARK not in copy.read_text(encoding="utf-8"):
            msg = f"{copy} was not written by this command, so nothing was changed"
            raise OutputError(msg)
    for copy in copies:
        copy.parent.mkdir(parents=True, exist_ok=True)
        copy.write_text(text, encoding="utf-8", newline="\n")
    return copies
