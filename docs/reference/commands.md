# Commands

Each command exits with another code than 0 when something needs your attention, so all of them fit in scripts, hooks and CI. `bmac <command> --help` shows the options in your terminal, and `bmac --version` shows which version you have. `python -m bmac` does the same as `bmac`.

## validate

Checks bookmark files, and writes nothing.

```sh
--8<-- "tests/usage/files/commands.sh:validate"
```

[Validation](validation.md) has the rules.

## build

Checks bookmark files, and writes the HTML. A file that is already up to date isn't touched. With several bookmark files, each needs an output of its own.

```sh
--8<-- "tests/usage/files/commands.sh:build"
```

| Option | Meaning |
| --- | --- |
| `-o`, `--output FILE` | Where the HTML goes, if there is one bookmark file. Wins over `output` in the file |
| `--root TITLE` | Put everything in one folder. Wins over `root` in the file |
| `-n`, `--dry-run` | Say what would be written, and write nothing |

## check

Fails if the HTML is missing, or differs from what `build` would write. It takes the same `--output` and `--root`.

```sh
--8<-- "tests/usage/files/commands.sh:check"
```

[Use hooks and CI](../guides/automate.md) runs it for you.

## convert

Converts between formats. The extension decides which: `.html`, `.yaml`, `.yml`, `.toml` or `.json`.

```sh
--8<-- "tests/usage/files/commands.sh:convert"
```

| Option | Meaning |
| --- | --- |
| `--from FORMAT` | The format of the input, if the extension doesn't say it: `yaml`, `toml`, `json`, `html`, or `chrome-json` for Chrome's own `Bookmarks` file |
| `-f`, `--force` | Replace the output if it already exists. Without it, `convert` stops, so that you don't lose edits |
| `--keep-icons` | Keep the icons in an export |
| `--on-error ACTION` | What to do with invalid bookmarks in a browser export: `fail` lists them all and writes nothing, `skip` leaves them out with a warning. The default is `fail` |
| `--strip-dates` | Leave out when bookmarks were added and changed |

It is mostly used to [import from a browser](../guides/importing.md).

## diff

Lists what changed between an earlier file and your bookmarks. The exit code is 1 if anything did.

```console
$ bmac diff last-import.html bookmarks.yaml
--8<-- "tests/usage/files/diff.txt"
```

| Option | Meaning |
| --- | --- |
| `--root TITLE` | Put the bookmarks in one folder before comparing, as `build` does. Wins over `root` in the file |

[Update your browser](../guides/updating.md) explains the output.

## fmt

Rewrites YAML files in one fixed layout, so that a diff only shows real changes. Comments, quotes and the order of everything stay as they are. It needs `bmac[fmt]`.

```sh
--8<-- "tests/usage/files/commands.sh:fmt"
```

| Option | Meaning |
| --- | --- |
| `--check` | Fail if a file would change, and write nothing |

There are good general formatters for TOML and JSON, so this is only for YAML.

## links

Checks that every URL still answers. The output and the exit code are those of lychee, which needs `bmac[links]`.

```sh
--8<-- "tests/usage/files/commands.sh:links"
```

[Find dead links](../guides/dead-links.md) explains how to install and use it.
