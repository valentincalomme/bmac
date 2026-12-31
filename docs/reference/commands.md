---
render_macros: true
---

# Commands

{# The options come from src/bmac/cli.py, so change their texts there. #}

Each command exits with another code than 0 when something needs your attention, so all of them fit in scripts, hooks and CI. `bmac <command> --help` shows the options in your terminal, and `bmac --version` shows which version you have. `python -m bmac` does the same as `bmac`.

| Exit code | What it means |
| --- | --- |
| 0 | Everything is fine. Warnings don't change that |
| 1 | A file has errors, can't be read, or is out of date. For `diff`, it also means that something changed |
| 2 | The command itself is wrong, such as an option that doesn't exist |

`links` is the exception: once the files are fine, it passes on the exit code of lychee. Results go to the standard output, and errors and warnings to the standard error.

## validate

Checks bookmark files, and writes nothing. You can also give it the export of a browser.

```sh
--8<-- "tests/usage/files/commands.sh:validate"
```

[Validation](validation.md) has the rules.

## build

Checks bookmark files, and writes the HTML. A file that is already up to date isn't touched. Several bookmark files each get an output of their own, unless you [merge them](../guides/several-files.md#merge-files-without-a-main-file).

```sh
--8<-- "tests/usage/files/commands.sh:build"
```

{{ options("build") }}

- If one of the files has an error, none of them is built.
- bmac makes the folder of the output if it doesn't exist.
- It refuses to write over a bookmark file, or to write two bookmark files to the same HTML.

## check

Fails if the HTML is missing, or differs from what `build` would write. It takes the same `--output`, `--root` and `--merge`, which have to match what you built with.

```sh
--8<-- "tests/usage/files/commands.sh:check"
```

[Use hooks and CI](../guides/automate.md) runs it for you.

## convert

Converts between formats. The extension decides which: `.html`, `.htm`, `.yaml`, `.yml`, `.toml` or `.json`.

```sh
--8<-- "tests/usage/files/commands.sh:convert"
```

{{ options("convert") }}

It is mostly used to [import from a browser](../guides/importing.md), but also to [switch to another format](../guides/writing.md#switch-to-another-format).

## diff

Lists what changed between an earlier file and your bookmarks. Each can be in any format. The exit code is 1 if anything changed.

```console
$ bmac diff last-import.html bookmarks.yaml
--8<-- "tests/usage/files/diff.txt"
```

{{ options("diff") }}

[Update your browser](../guides/updating.md) explains the output.

## fmt

Rewrites YAML files in one fixed layout, so that a diff only shows real changes. Comments, quotes and the order of everything stay as they are. It needs `bmac[fmt]`.

```sh
--8<-- "tests/usage/files/commands.sh:fmt"
```

{{ options("fmt") }}

If one of the files can't be read, none of them is changed. bmac also leaves a file alone, with an error, if the new layout would change what it means.

[Keep the layout the same](../guides/writing.md#keep-the-layout-the-same) has an example. [Write every URL the same way](../guides/rules.md#write-every-url-the-same-way) shows what `--urls` changes.

There are good general formatters for TOML and JSON, so this is only for YAML.

## links

Checks that every URL still answers. The output and the exit code are those of lychee, which needs `bmac[links]`.

```sh
--8<-- "tests/usage/files/commands.sh:links"
```

If a file has errors, bmac shows those and doesn't start lychee. [Find dead links](../guides/dead-links.md) explains how to install and use it.

## skill

Writes instructions for AI agents to `.agents/skills` and `.claude/skills` in the current folder. It replaces what it wrote earlier, and stops if one of the files is your own or a link.

```sh
bmac skill
```

[Coding agents](../guides/agents.md) shows what an agent is told.
