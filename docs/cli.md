# Command line

Every command takes one or more source files and exits with a non-zero code when something
needs attention, so it fits in scripts, hooks and CI. The commands below are run, in this
order, by the test suite.

## validate

Check sources without writing anything.

```sh
--8<-- "tests/usage/files/commands.sh:validate"
```

## build

Validate, then write the HTML. An HTML file that is already up to date is left untouched.

```sh
--8<-- "tests/usage/files/commands.sh:build"
```

| Option | Meaning |
| --- | --- |
| `-o`, `--output FILE` | Output file (one source only). Wins over the file's `output` setting. |
| `--root TITLE` | Wrap everything in one folder. Wins over the file's `root` setting. |
| `-n`, `--dry-run` | Say what would be written, write nothing. |

## check

Fail if the built HTML is missing or differs from what `build` would write. Use it in CI
to catch a source that was edited without rebuilding. It takes the same `-o` and `--root`.

```sh
--8<-- "tests/usage/files/commands.sh:check"
```

## convert

Convert between formats, chosen by extension: `.html`, `.yaml`/`.yml`, `.toml` and `.json`.
Mostly used to [import a browser export](importing.md).

```sh
--8<-- "tests/usage/files/commands.sh:convert"
```

| Option | Meaning |
| --- | --- |
| `--from FORMAT` | Input format when the extension doesn't say: `yaml`, `toml`, `json`, `html` or `chrome-json` (Chrome's `Bookmarks` file). |
| `--keep-icons` | Keep embedded favicons (dropped by default: they are large). |
| `--strip-dates` | Drop added and modified dates. |

## diff

List what changed between an earlier file, typically the HTML you last imported, and the
current source. Bookmarks are matched by URL, so reordering alone is not a change. The exit
code is 1 when anything changed, like `diff`. `--root` (or the file's `root` setting) wraps
the source first, as `build` does.

```console title="bmac diff last-import.html bookmarks.yaml"
--8<-- "tests/usage/files/diff.txt"
```

## links

Check that every URL in the sources still answers. This needs the optional `links` extra,
which installs [deadlink](https://pypi.org/project/deadlink/):

```sh
pip install 'bmac[links]'
--8<-- "tests/usage/files/commands.sh:links"
```

bmac validates the sources first, then runs `deadlink check` on them and passes its output
and exit code through. Timeouts, ignored hosts and caching are set in deadlink's own
config file, `~/.config/deadlink/deadlink.toml`.

!!! note
    deadlink is a separate, closed-source program; bmac only calls it. A built-in checker
    may replace it later.
