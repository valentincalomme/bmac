# Coding agents

An agent such as Claude Code, Codex or Cursor can edit your bookmarks, but it may not know bmac. The `skill` command writes instructions that tell it how to write the file, which commands to run, and when to ask you first:

```console
$ bmac skill
wrote .agents/skills/bmac/SKILL.md
wrote .claude/skills/bmac/SKILL.md
```

<img alt="A terminal, where bmac skill writes two files, and the first lines say when an agent should use them" src="../assets/recordings/skill.gif">

Both files are the same [Agent Skill](https://agentskills.io). The first folder is shared by several tools, and Claude Code reads the second. Run the command in the main folder of your repository, and commit the files.

They describe the version of bmac that you have, so run the command again after an update. It replaces only files that it wrote itself.

## What the agent is told

- To edit the bookmark file, and never the HTML
- To run `bmac validate` after each edit, and to build the HTML if it is in the repository
- How to write bookmarks, folders and separators, and what bmac refuses
- To ask before it removes a duplicate or a dead link, relaxes your rules, or replaces a file

This is the whole text. The test suite runs its example and commands, as it does for this site:

````markdown title="SKILL.md"
--8<-- "src/bmac/.agents/skills/bmac/SKILL.md"
````

## Other ways to find it

- `bmac --help` ends with the address of this site and the place of the skill on your computer, for an agent in a project without the files.
- If bmac is a dependency of your project, [Library Skills](https://library-skills.io) finds the skill in the package. `uvx library-skills` links to the skills of all your packages at once. Use either that or `bmac skill`, which refuses to write through such a link.

## Don't rely on it alone

An agent can overlook instructions. A [hook or a check in CI](automate.md) can't be overlooked in the same way, so use one of those too.
