# Organize a long file

Deeply nested folders are hard to edit. You can list bookmarks with the path of their folder instead, or split the file into several.

## Use a flat list

Write `bookmarks` instead of `items`, and give each one a `folder`:

```yaml title="flat.yaml"
--8<-- "tests/usage/files/flat.yaml"
```

A slash makes a folder in a folder, so the title of a folder can't contain one. Folders appear in the order in which you first name them. `toolbar_folder` names the one that goes on the bookmarks bar.

This is often easier in TOML, and in lists that you sort. A flat list has no separators, and a file can't have both `bookmarks` and `items`.

## Split it into several files

Replace a part of the list with `include`, and move that part to another file. Each team can then look after its own:

=== "bookmarks.yaml"

    ```yaml
    --8<-- "tests/usage/files/split/bookmarks.yaml"
    ```

=== "python.yaml"

    ```yaml
    --8<-- "tests/usage/files/split/python.yaml"
    ```

You still build only the first file:

```console
$ bmac build split/bookmarks.yaml
wrote split/bookmarks.html
```

The path is relative to the file that has the `include`. An included file can include others, also in another format. It needs `items`, and can have [settings of its own](#build-a-part-by-itself).

### Use one file per folder

Add `as_folder: true`, and the file becomes a folder with the `title` of that file:

=== "bookmarks.yaml"

    ```yaml
    --8<-- "tests/usage/files/folders/bookmarks.yaml"
    ```

=== "python.yaml"

    ```yaml
    --8<-- "tests/usage/files/folders/python.yaml"
    ```

The folder has only a title. To give it a description or put it on the bookmarks bar, write the folder in the main file, with the `include` in its `items`.

### Find a mistake in an included file

A mistake in an included file is reported at the `include`, with the name of the file and the place in it. If you use the git hooks, [make them watch every part](automate.md#watch-files-that-are-included).

### Build a part by itself

A file can be a part of another and also have its own HTML:

=== "bookmarks.yaml"

    ```yaml
    --8<-- "tests/usage/files/parts/bookmarks.yaml"
    ```

=== "links/python.yaml"

    ```yaml
    --8<-- "tests/usage/files/parts/links/python.yaml"
    ```

You can now build either one, or both:

```console
$ bmac build parts/bookmarks.yaml parts/links/python.yaml
wrote parts/bookmarks.html
wrote parts/links/python.html
```

The bookmarks in `python.html` are in a folder Python Guild, because of `root`. In `bookmarks.html` they are in the folder Python, because settings count only in the file that you build:

| Key in the included file | What happens |
| --- | --- |
| `output`, `root` | Used only when you build that file |
| `rules` | The same. The main file decides for the whole collection |
| `title` | Used only with [`as_folder`](#use-one-file-per-folder) |

So if `python.yaml` accepts an extra URL scheme in its `rules`, the main file has to accept it too.
