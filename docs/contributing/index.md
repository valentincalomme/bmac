# How to help

## Report a problem or suggest something

[Open an issue](https://github.com/valentincalomme/bmac/issues/new). For a problem, add the command, what you expected, and a small bookmark file that shows it. For something that puts people at risk, follow the [security policy](https://github.com/valentincalomme/bmac/security/policy) instead.

## Set up the project

You need [uv](https://docs.astral.sh/uv/) and [just](https://just.systems). [mise](https://mise.jdx.dev/getting-started.html) installs both, with the versions that CI uses:

```sh
mise trust && mise install
just install   # sets up .venv and the git hooks
just check     # runs the linters, type checker and tests
```

`just` lists all commands. CI and the git hooks call the same ones. These are the ones you need most:

| Command | What it does |
| --- | --- |
| `just check` | Runs the linters, type checker and tests |
| `just fix` | Fixes what the linters can fix, and formats the files |
| `just test -k toml` | Runs some of the tests |
| `just test-on 3.11` | Runs the tests on another Python version, in an environment of its own |
| `just sync` | Puts the real output of bmac into the documentation and its examples |
| `just explore` | Runs the property tests with thousands of new examples |
| `just serve-docs` | Shows this site while you work on it |
| `just links` | Finds dead links, also on other sites. This runs every week, and not on each pull request |
| `just ci` | Runs what CI runs, except for the other systems and Python versions |

## Find your way

| Place | What is there |
| --- | --- |
| `src/bmac/model.py` | The model that every format reads into and writes from |
| `src/bmac/formats` | A module for each format. `_authored.py` has the shape that YAML, TOML and JSON share |
| `src/bmac/checks` | The rules of `bmac validate`, and the link checker |
| `src/bmac/cli.py` | The commands. They only read options and print, and call the library for the rest |
| `tests` | A file for each subject |
| `tests/usage` | The examples that this site shows |
| `.config` | The settings of each tool. `pyproject.toml` only describes the package |

To add a format, write a reader or writer with the methods in `formats/_protocols.py`, and add its extension to `_files.py`. The property tests in `tests/test_roundtrip.py` show what it has to keep.

## Write tests and documentation

- Name a test after what bmac should do, so that a failure explains itself.
- The tests have to cover every line and branch, or `just test` fails. If no test can reach a line, remove it.
- If you find a bug that you can't fix now, add a test for it and mark it with `@pytest.mark.xfail(raises=AssertionError, reason="..., see #12")`. Remove the mark with the fix.
- Examples in the documentation come from `tests/usage`, so that they always work. Add a new one there, and include it in the page. The tests also run each `console` block of a page that starts with `$ bmac`, from top to bottom, and compare the output. Write only the `$` lines, and `just sync` fills in the output. It also updates every example after you change a message or a layout. Read the diff before you commit it, because the command records what happens, and not what should happen.
- The options in the [command reference](../reference/commands.md) come from `src/bmac/cli.py`. To change a text there, change the help of the option.
- If a linter is wrong about a line, say why in a comment above it, and name the rule.

## See your documentation online

The `deploy-docs` workflow publishes two versions, at each push to `main` and after each release:

| Address | Version |
| --- | --- |
| [`/bmac/`](https://valentincalomme.github.io/bmac/) | The last release. Trial versions only count until there is a final one |
| [`/bmac/dev/`](https://valentincalomme.github.io/bmac/dev/) | `main`, with a banner that says so |

So a change shows up in `dev` at once, and at the main address when it is released. That also goes for a correction in the text. A page that is new on `main` already has its later address too, with the banner, so links to it work before the release.

Link to the main address, except in texts for contributors, such as `CONTRIBUTING.md`. They are about `main`, so they need `dev`.

## Open a pull request

[Commits and pull requests](pull-requests.md) has the format for titles, commits and the changelog. Read the [design decisions](decisions.md) first if you change how bmac behaves.
