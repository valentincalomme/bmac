# Quick start

You write bookmarks in a file, bmac checks it, and your browser imports the result.

## Install bmac

=== "uv"

    ```sh
    uv tool install bmac
    ```

=== "pipx"

    ```sh
    pipx install bmac
    ```

=== "pip"

    ```sh
    pip install bmac
    ```

bmac runs on Python 3.11 to 3.15. Three features need an extra: `bmac[toml]` writes TOML files, `bmac[fmt]` formats YAML files, and `bmac[links]` finds dead links.

## Write some bookmarks

```yaml title="bookmarks.yaml"
--8<-- "tests/usage/files/bookmarks.yaml"
```

A bookmark is a title and a URL. Something with `items` is a folder, and `---` draws a line between two items. `toolbar: true` puts the folder on the bookmarks bar.

## Build the HTML

```console
$ bmac build bookmarks.yaml
wrote bookmarks.html
```

Import `bookmarks.html` in the bookmark manager of your browser, and you're done.

## See what a mistake looks like

bmac refuses a file with mistakes, and says where each one is:

```yaml title="invalid.yaml"
--8<-- "tests/usage/files/invalid.yaml"
```

```console
$ bmac validate invalid.yaml
--8<-- "tests/usage/files/invalid.txt"
```

Counting starts at 0, so `items[1].items[0]` is the first entry in the second item of the file. [Validation](../reference/validation.md) lists every rule.

## When you need more

- **I already have bookmarks.** [Import them from your browser](../guides/importing.md).
- **How do I share them with my team?** The [tutorial](tutorial.md) sets up a repository for it.
- **The file gets long.** [Use a flat list](../guides/organizing.md), or [split it into several files](../guides/several-files.md).
- **What will an import change?** [Compare it with the last one](../guides/updating.md).
- **Do all these links still work?** [Find dead links](../guides/dead-links.md).
