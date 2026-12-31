# Use hooks and CI

When bookmarks are in a repository, a git hook can build the HTML with every commit, and CI can check that nobody forgot.

## Build with every commit

The hooks work with [prek](https://prek.j178.dev) and [pre-commit](https://pre-commit.com). Choose the ones you need:

```yaml title=".pre-commit-config.yaml"
--8<-- "tests/usage/files/pre-commit-config.yaml"
```

| Hook | What it does |
| --- | --- |
| `bmac-build` | Checks the source and builds the HTML |
| `bmac-check` | Fails if the HTML in the commit is missing or out of date |
| `bmac-validate` | Only checks the source, for when you don't commit the HTML |
| `bmac-fmt` | Rewrites YAML in one [fixed layout](../reference/commands.md#fmt), and fails if anything changed |

### Use other file names

The hooks look for `bookmarks.yaml` and `bookmarks.yml`. Set `files` to match other names, and `args` to pass options:

```yaml
      - id: bmac-build
        files: ^team\.toml$
        args: ["--root", "Team"]
```

### Watch files that are included

If you [split your bookmarks](organizing.md#split-it-into-several-files), build the main file whenever any part changes:

```yaml
      - id: bmac-build
        files: ^bookmarks/        # the main file and everything it includes
        pass_filenames: false
        args: [bookmarks/bookmarks.yaml]
```

## Check pull requests

```yaml title=".github/workflows/bookmarks.yml"
--8<-- "tests/usage/files/workflow.yml"
```

This fails when the source has a mistake, or when the HTML is out of date.

| Input | Default | Meaning |
| --- | --- | --- |
| `command` | `check` | `check`, `build` or `validate` |
| `files` | `bookmarks.yaml` | Bookmark files, separated by spaces or new lines |
| `output` | | Where the HTML goes, if there is one bookmark file |
| `root` | | Put everything in one folder with this title |
| `dry-run` | `false` | With `build`, write nothing |

With another CI system, install bmac and run `bmac check bookmarks.yaml`.
