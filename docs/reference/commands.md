---
render_macros: true
---

# Commands

{# The options come from src/bmac/cli.py, so change their texts there. #}

Each command exits with another code than 0 when something needs your attention, so all of them fit in scripts, hooks and CI. `bmac <command> --help` shows the options in your terminal, and `bmac --version` shows which version you have. `python -m bmac` does the same as `bmac`.

## validate

Checks bookmark files, and writes nothing.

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

## check

Fails if the HTML is missing, or differs from what `build` would write. It takes the same `--output`, `--root` and `--merge`, which have to match what you built with.

```sh
--8<-- "tests/usage/files/commands.sh:check"
```

[Use hooks and CI](../guides/automate.md) runs it for you.

## convert

Converts between formats. The extension decides which: `.html`, `.yaml`, `.yml`, `.toml` or `.json`.

```sh
--8<-- "tests/usage/files/commands.sh:convert"
```

{{ options("convert") }}

It is mostly used to [import from a browser](../guides/importing.md).

## diff

Lists what changed between an earlier file and your bookmarks. The exit code is 1 if anything did.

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

[Write every URL the same way](../guides/rules.md#write-every-url-the-same-way) shows what `--urls` changes.

There are good general formatters for TOML and JSON, so this is only for YAML.

## links

Checks that every URL still answers. The output and the exit code are those of lychee, which needs `bmac[links]`.

```sh
--8<-- "tests/usage/files/commands.sh:links"
```

[Find dead links](../guides/dead-links.md) explains how to install and use it.
