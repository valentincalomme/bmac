---
render_macros: true
---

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

CI and the git hooks call the same commands. `just` lists them all, in the same groups as here:

{# The tables come from the comments in the justfile. #}

{{ recipes() }}

`just test` and the commands that start with it, except `test-all`, also take options for pytest, as in `just test-on 3.11 -k toml`.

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
- The recordings of the terminal come from the scripts in `docs/recordings`, one for each command. [Change a recording](#change-a-recording) explains how.
- The options in the [command reference](../reference/commands.md) come from `src/bmac/cli.py`. To change a text there, change the help of the option. The tables of [hooks and action inputs](../guides/automate.md) come from `.pre-commit-hooks.yaml` and `action.yml`, and the one with commands on this page from the `justfile`.
- If a linter is wrong about a line, say why in a comment above it, and name the rule.

## Change a recording

[VHS](https://github.com/charmbracelet/vhs) types the commands in a script, such as `docs/recordings/fmt.tape`, and records what bmac really prints. The recordings are not in the repository. The `deploy-docs` workflow makes them when it publishes the site, and publishes nothing if a command doesn't print what the script waits for.

`just record fmt` makes one of them, and `just record` makes all. Build the site first with `just docs`, which empties `site`, and then open `site/assets/recordings/fmt.gif`. The first time, mise downloads VHS, ffmpeg and the font, about 70 MB. On macOS and Windows, install [JetBrains Mono](https://www.jetbrains.com/lp/mono/) yourself, or the recording has another font.

- The commands run in a copy of `tests/usage/files`. The tests run them too, so a script that no longer fits bmac fails there first.
- A new command needs a recording in a guide, or a test fails. `settings.tape` holds the look that all of them share.
- Show it with an `<img>` tag, as the other guides do. `just docs` runs before the recordings are made, and fails on a Markdown image that is not there yet.
- Keep the text version of an important example next to the recording, because nobody can copy or search a picture. Say in the alternative text what happens.
- Choose `Height` so that the last frame shows everything.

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
