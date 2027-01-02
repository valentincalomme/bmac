# bmac

<img src="https://raw.githubusercontent.com/valentincalomme/bmac/main/docs/assets/logo.png" alt="Logo of bmac: a box with code on the front, filled with coloured bookmarks" width="180">

[![Version](https://img.shields.io/github/v/release/valentincalomme/bmac?include_prereleases&label=version)](https://pypi.org/project/bmac/#history)
[![Python versions](https://img.shields.io/python/required-version-toml?tomlFilePath=https%3A%2F%2Fraw.githubusercontent.com%2Fvalentincalomme%2Fbmac%2Fmain%2Fpyproject.toml)](https://github.com/valentincalomme/bmac/blob/main/pyproject.toml)
[![Status](https://img.shields.io/pypi/status/bmac)](https://pypi.org/project/bmac/)
[![Downloads per month](https://img.shields.io/pypi/dm/bmac)](https://pypistats.org/packages/bmac)
[![Used by](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fpackages.ecosyste.ms%2Fapi%2Fv1%2Fregistries%2Fpypi.org%2Fpackages%2Fbmac&query=%24.dependent_repos_count&suffix=%20repositories&label=used%20by&color=blue)](https://github.com/valentincalomme/bmac/network/dependents)
[![License: MIT](https://img.shields.io/github/license/valentincalomme/bmac)](https://github.com/valentincalomme/bmac/blob/main/LICENSE)
[![Slimify](https://img.shields.io/endpoint?url=https%3A%2F%2Fvalentincalomme.github.io%2Fbmac%2Fbadge.json)](https://github.com/valentincalomme/slimify)

[![CI](https://github.com/valentincalomme/bmac/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/valentincalomme/bmac/actions/workflows/ci.yml)
[![Test coverage](https://img.shields.io/badge/dynamic/toml?url=https%3A%2F%2Fraw.githubusercontent.com%2Fvalentincalomme%2Fbmac%2Fmain%2F.config%2Fcoverage.toml&query=%24.report.fail_under&suffix=%25&label=coverage&color=brightgreen)](https://github.com/valentincalomme/bmac/blob/main/.config/coverage.toml)
[![ty](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fastral-sh%2Fty%2Fmain%2Fassets%2Fbadge%2Fv0.json)](https://github.com/astral-sh/ty)
[![Ruff](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fastral-sh%2Fruff%2Fmain%2Fassets%2Fbadge%2Fv2.json)](https://github.com/astral-sh/ruff)
[![uv](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fastral-sh%2Fuv%2Fmain%2Fassets%2Fbadge%2Fv0.json)](https://github.com/astral-sh/uv)
[![Docs: Zensical](https://img.shields.io/badge/docs-Zensical-FFA656?logo=zensical)](https://valentincalomme.github.io/bmac/)

Bookmarks as code: write your bookmarks in a text file, and build one HTML file that Chrome, Firefox, Safari, Edge and Brave can import.

Browsers can't show who changed a bookmark, or let a team review it. A text file in a repository can. bmac checks that file, finds mistakes such as duplicates and empty folders, and builds the HTML for you.

<!-- --8<-- [start:demo] -->
![A terminal, where bmac validates a bookmark file, builds the HTML, and lists what changed since the last import](https://valentincalomme.github.io/bmac/assets/recordings/demo.gif)
<!-- --8<-- [end:demo] -->

## Install

You need Python 3.11 or later.

```sh
uv tool install bmac   # or: pipx install bmac
```

## Quick start

Write a `bookmarks.yaml`:

```yaml
title: Platform Team Bookmarks
output: bookmarks.html
items:
  - title: Python
    toolbar: true
    items:
      - Pydantic: https://docs.pydantic.dev
      - title: Ruff
        url: https://docs.astral.sh/ruff
        tags: [python, lint]
        description: Linter and formatter
      - ---
      - title: Tooling
        items:
          - uv: https://docs.astral.sh/uv
  - Python Package Index: https://pypi.org
```

Build it, and import `bookmarks.html` in the bookmark manager of your browser:

```sh
bmac build bookmarks.yaml
```

Or start from the bookmarks you have. Export them from your browser, and convert the file:

```sh
bmac convert exported.html imported.yaml
```

## Keep it up to date in a repository

With [prek](https://prek.j178.dev) or [pre-commit](https://pre-commit.com), every commit rebuilds the HTML:

```yaml
repos:
  - repo: https://github.com/valentincalomme/bmac
    rev: v0.1.1
    hooks:
      - id: bmac-build
```

In GitHub Actions, this fails when someone changed the source without building it:

```yaml
- uses: valentincalomme/bmac@v0.1.1
  with:
    command: check
    files: bookmarks.yaml
```

[Use hooks and CI](https://valentincalomme.github.io/bmac/guides/automate/) lists the other hooks and inputs.

## Features

- Write bookmarks in YAML, TOML or JSON, nested or as a flat list.
- [Use several files](https://valentincalomme.github.io/bmac/guides/several-files/): include one in another, make a folder of each, or merge them.
- `bmac build` writes the HTML. The same source always gives the same file.
- `bmac check` fails when the HTML is missing or out of date.
- `bmac validate` finds duplicates, empty folders, unknown keys and unusable URLs, and says where each one is.
- [Rules](https://valentincalomme.github.io/bmac/guides/rules/) in the file decide what is accepted: duplicates or not, only https, only some sites, or a description for each bookmark. A folder can have its own.
- `bmac convert` reads a browser's HTML export, or Chrome's own `Bookmarks` file, and converts between all formats.
- `bmac diff` shows what was added, removed, moved or renamed since your last import.
- `bmac fmt` gives YAML files one fixed layout, and keeps the comments. With `--urls`, it also writes every URL the same way. It needs `bmac[fmt]`.
- `bmac links` finds dead links. It needs `bmac[links]`, which installs [lychee](https://lychee.cli.rs).
- `bmac skill` tells [coding agents](https://valentincalomme.github.io/bmac/guides/agents/) how to edit your bookmarks, and when to ask you first.
- Everything also works [from Python](https://valentincalomme.github.io/bmac/reference/python/), with types.

## What to expect

- Browsers never merge an import with the bookmarks you have. To update, delete the earlier import first. With `--root "Team"`, everything is in one folder, so that is a single step.
- Converting an export keeps titles, folders, tags, descriptions and dates. It leaves out the icons unless you add `--keep-icons`, because they make the file hard to read.
- Writing TOML needs `bmac[toml]`. Reading it doesn't.

## Documentation

- [Get started](https://valentincalomme.github.io/bmac/start/): a quick start, and a tutorial from your browser to a repository
- [Guides](https://valentincalomme.github.io/bmac/guides/): writing, importing, updating and checking bookmarks
- [Reference](https://valentincalomme.github.io/bmac/reference/): every command, key and rule, and the Python functions

## Contributing

[How to help](https://valentincalomme.github.io/bmac/contributing/) explains how to report a problem or change something. Report vulnerabilities [in private](https://github.com/valentincalomme/bmac/security/policy).

## License

[MIT](https://github.com/valentincalomme/bmac/blob/main/LICENSE)
