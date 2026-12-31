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

The path is relative to the file that has the `include`. An included file can include others, also in another format. It has only `items` or `bookmarks`, and a `title` if you like.

### Include a flat list

A [flat list](#use-a-flat-list) can be a part too, for example a TOML file that someone keeps sorted:

=== "bookmarks.yaml"

    ```yaml
    --8<-- "tests/usage/files/flat-part/bookmarks.yaml"
    ```

=== "links.toml"

    ```toml
    --8<-- "tests/usage/files/flat-part/links.toml"
    ```

Its folders go where the `include` is. So here the folder Work has a folder Python, with Pydantic and the folder Tooling in it.

- Folders with the same title stay apart. If two files both have a folder Python, you get two.
- A `toolbar_folder` has to end up at the top level, so include that file there and not in a folder.
- A flat list can't have an `include` itself.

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
