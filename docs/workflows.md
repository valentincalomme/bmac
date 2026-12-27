# Hooks and CI

Keep `bookmarks.yaml`, and if you like the built `bookmarks.html`, in a repository, and let
hooks or CI keep them valid and in sync.

## prek or pre-commit

```yaml title=".pre-commit-config.yaml"
--8<-- "tests/usage/files/pre-commit-config.yaml"
```

| Hook | Does |
| --- | --- |
| `bmac-build` | Validates and rebuilds the HTML on commit |
| `bmac-check` | Fails if the committed HTML is missing or stale |
| `bmac-validate` | Validates only |

The hooks run on files named `bookmarks.yaml` or `bookmarks.yml`. Set `files:` to match other
names and `args:` for options, for example `args: ["--root", "Team"]`. If a source uses
`include:`, run the hook on the main source whenever any part changes:

```yaml
      - id: bmac-build
        files: ^bookmarks/        # the main source and everything it includes
        pass_filenames: false
        args: [bookmarks/bookmarks.yaml]
```

## GitHub Actions

```yaml title=".github/workflows/bookmarks.yml"
--8<-- "tests/usage/files/workflow.yml"
```

| Input | Default | Meaning |
| --- | --- | --- |
| `command` | `check` | `check`, `build` or `validate` |
| `files` | `bookmarks.yaml` | Sources, separated by spaces or new lines |
| `output` | | Output file, for one source |
| `root` | | Wrap everything in one folder |
| `dry-run` | `false` | With `build`, write nothing |

!!! info
    Other repositories can only use the hooks and the action once this repository is public
    and has a release tag such as `v0.1.0`.
