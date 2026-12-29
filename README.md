# bmac

**Bookmarks as code.** Write your bookmarks in a YAML file you can diff and review,
validate them, and build one HTML file that Chrome, Firefox, Safari, Edge or Brave can import.

Works on Python 3.11 to 3.15. Documentation: <https://valentincalomme.github.io/bmac/>
(source in `docs/`, examples included from `tests/usage/`).

> Status: early. YAML in, HTML out, and browser exports back to YAML.

## Quickstart

```sh
uv tool install git+https://github.com/valentincalomme/bmac   # until it is on PyPI
bmac validate bookmarks.yaml
bmac build bookmarks.yaml            # writes bookmarks.html next to it
bmac build bookmarks.yaml -o dist/bookmarks.html --root "Team Bookmarks"
bmac build --dry-run bookmarks.yaml  # show what would change, write nothing
bmac check bookmarks.yaml            # exit 1 if the HTML is missing or out of date
bmac links bookmarks.yaml            # exit 1 if any URL is dead (needs bmac[links])
```

`links` uses [deadlink](https://pypi.org/project/deadlink/), installed with
`pip install 'bmac[links]'`. Its settings (timeout, ignored hosts, …) live in
`~/.config/deadlink/deadlink.toml`. deadlink is a separate, closed-source program; bmac only calls it.

Start from what your browser already has:

```sh
bmac convert exported.html bookmarks.yaml        # icons dropped, dates kept
bmac convert exported.html bookmarks.yaml --keep-icons --strip-dates
```

`convert` works between any of `.html`, `.yaml`/`.yml`, `.toml` and `.json`, chosen by extension.
Writing TOML needs the extra: `pip install 'bmac[toml]'` (reading uses the standard library).
It reports what `build` would reject (duplicates, empty folders) without failing.

Every command takes several source files at once, which suits pre-commit hooks and CI.

Then import the HTML file from your browser's bookmark manager.

## Use it in a repository

Keep `bookmarks.yaml` (and, if you like, the built `bookmarks.html`) in a repository and let
hooks or CI keep them honest. These need this repository to be public, or reachable by
the runner.

### prek or pre-commit

```yaml
repos:
  - repo: https://github.com/valentincalomme/bmac
    rev: v0.1.0  # a tag or commit
    hooks:
      - id: bmac-build     # rebuild HTML on commit
      # - id: bmac-check   # or: fail if the committed HTML is stale
      # - id: bmac-validate
```

The hooks run on files named `bookmarks.yaml` or `bookmarks.yml`; set `files:` to change that,
and `args:` for options such as `["--root", "Team"]`.

### GitHub Actions

```yaml
- uses: actions/checkout@v4
- uses: valentincalomme/bmac@v0.1.0
  with:
    command: check          # check (default), build or validate
    files: bookmarks.yaml   # space or newline separated
    # output: site/bookmarks.html
    # root: Team Bookmarks
    # dry-run: true         # with build
```

`check` fails the job when someone edits the YAML without rebuilding the HTML. `build` lets a
workflow produce the HTML itself, for example before publishing it.

## The file

```yaml
title: Platform Team Bookmarks
items:
  - title: Python
    toolbar: true
    items:
      - Pydantic: https://docs.pydantic.dev
      - title: Ruff
        url: https://docs.astral.sh/ruff
        tags: [python, lint]
      - ---
      - title: Tooling
        items:
          - uv: https://docs.astral.sh/uv
```

The same shape works in TOML (`bookmarks.toml`) and JSON:

```toml
title = "Platform Team Bookmarks"

[[items]]
title = "Python"
toolbar = true
items = [
  { Pydantic = "https://docs.pydantic.dev" },
  { title = "Ruff", url = "https://docs.astral.sh/ruff", tags = ["python", "lint"] },
  "---",
]
```

A folder holds one ordered `items` list. Each entry's kind comes from its shape:

| Entry | Kind |
| --- | --- |
| Mapping with `url` | Bookmark: `title`, `url`, optional `tags`, `description`, `add_date`, `last_modified`, `icon`, `attrs` |
| Mapping with `items` | Folder: `title`, `items`, optional `toolbar`, `description`, `add_date`, `last_modified`, `attrs` |
| `Title: url` | Bookmark shorthand |
| `---` | Separator |

Top-level settings: `title`, `output` (where `build` writes, relative to the YAML file),
`root` (wrap everything in one folder of that name), `allow_schemes` (extra URL schemes to accept) and
`allow_duplicates` (turn duplicate-URL errors into warnings).

## What survives a round trip

Reading an export keeps titles, URLs, folders, separators, descriptions, tags, dates,
icons and the toolbar flag. Any other attribute (Firefox's `SHORTCUTURL`, `ICON_URI`, …)
is kept in `attrs`, with its name upper-cased. Building the YAML again gives HTML that
imports the same, not byte-identical HTML: whitespace and attribute order may differ.

## Validation

`build` and `validate` fail with a located message, for example
`error: items[0].items[2].url: duplicate of items[0].items[0]`, when:

- a key is unknown (`attrs` is the only free-form mapping);
- a URL has no scheme, or a scheme outside http, https, ftp, file, mailto, about and `allow_schemes`;
- the same URL appears twice (a warning with `allow_duplicates: true`);
- a folder is empty;
- more than one folder, or a nested folder, sets `toolbar: true`.

`javascript:` bookmarklets are accepted with a warning.

## Updating an import

Browsers import a file next to your existing bookmarks; they never merge. To update,
delete the previously imported bookmarks and import the new file. Building with
`--root "Name"` puts everything in one folder, which makes that a single delete.

## Development

```sh
just sync       # install
just hooks      # install the Git hooks (prek)
just check      # lint, typecheck and test
just lint       # ruff
just typecheck  # ty
just test       # pytest + hypothesis
just build      # build examples/bookmarks.yaml
just docs       # serve the documentation locally
```

`mise.toml` lists the tools (uv, just, prek) for anyone using mise; nothing requires it.
Hooks in `.pre-commit-config.yaml` run through [prek](https://github.com/j178/prek) and call `just`.
