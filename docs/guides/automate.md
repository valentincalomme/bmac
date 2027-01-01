---
render_macros: true
---

# Use hooks and CI

{# The tables come from .pre-commit-hooks.yaml and action.yml, so change their texts there. #}

When bookmarks are in a repository, a git hook can build the HTML with every commit, and CI can check that nobody forgot.

## Build with every commit

The hooks work with [prek](https://prek.j178.dev) and [pre-commit](https://pre-commit.com). Choose the ones you need:

```yaml title=".pre-commit-config.yaml"
--8<-- "tests/usage/files/pre-commit-config.yaml"
```

{{ hooks() }}

### Use other file names

bmac reads any YAML, TOML or JSON file, whatever its name. Only the hooks look for `bookmarks.yaml`, `bookmarks.yml` or `bookmarks.toml`, because a repository usually has other YAML files too. Set `files` to the name of yours, and `args` to pass options:

```yaml title=".pre-commit-config.yaml"
--8<-- "tests/usage/files/other-name-hook.yaml"
```

`files` is a regular expression, so a dot needs a backslash. To use every file in a folder, write `files: ^links/.*\.ya?ml$`. In the [GitHub Action](#check-pull-requests), set `files` to the name itself, as in `files: team-links.yml`.

### Watch files that are included

If you [split your bookmarks](several-files.md), build the main file whenever any part changes:

```yaml
      - id: bmac-build
        files: ^bookmarks/        # the main file and everything it includes
        pass_filenames: false
        args: [bookmarks/bookmarks.yaml]
```

Hooks don't run when you only delete a file. If you [include files with a pattern](several-files.md#include-every-file-in-a-folder), check in CI too, so that the HTML doesn't keep the bookmarks of a file that is gone.

If the parts have [their own HTML](several-files.md#build-a-part-by-itself) too, use the hook twice. A hook gets only the files that changed, so one hook would leave the HTML of the main file out of date:

```yaml title=".pre-commit-config.yaml"
--8<-- "tests/usage/files/parts-hooks.yaml"
```

## Check pull requests

```yaml title=".github/workflows/bookmarks.yml"
--8<-- "tests/usage/files/workflow.yml"
```

This fails when the source has a mistake, or when the HTML is missing or out of date. The log says what to do:

```console
$ bmac check bookmarks.yaml
bookmarks.html is missing; run: bmac build bookmarks.yaml
```

Here someone adds a bookmark and forgets to build:

<img alt="A terminal, where bmac check says that the HTML is out of date after an edit, and that it is up to date after a build" src="../assets/recordings/check.gif">

{{ inputs() }}

`validate` ignores `output`, `root` and `dry-run`. The names of the files can't have spaces. For anything else that bmac can do, such as [`--merge`](several-files.md#merge-files-without-a-main-file), run it in a step of your own.

With another CI system, install bmac and run `bmac check bookmarks.yaml`.
