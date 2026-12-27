# Writing bookmarks

A bookmark file is a title, some settings, and one ordered `items` list. Folders hold their
own `items` list, so bookmarks, folders and separators keep the order you write them in.

=== "YAML"

    ```yaml title="bookmarks.yaml"
    --8<-- "tests/usage/files/bookmarks.yaml"
    ```

=== "TOML"

    ```toml title="bookmarks.toml"
    --8<-- "tests/usage/files/bookmarks.toml"
    ```

=== "JSON"

    ```json title="bookmarks.json"
    --8<-- "tests/usage/files/bookmarks.json"
    ```

All three files describe exactly the same bookmarks; a test checks it. Reading TOML uses
the standard library; writing it (for example with `bmac convert`) needs `pip install 'bmac[toml]'`.

## Entries

An entry's kind comes from its shape, so you never write a `type`:

| Entry | Kind | Keys |
| --- | --- | --- |
| Mapping with `url` | Bookmark | `title`, `url`; optional `tags`, `description`, `add_date`, `last_modified`, `icon`, `attrs` |
| Mapping with `items` | Folder | `title`, `items`; optional `toolbar`, `description`, `add_date`, `last_modified`, `attrs` |
| `Title: url` | Bookmark | shorthand for a bookmark with only a title and a URL |
| `---` | Separator | a line between items |

`attrs` keeps browser-specific attributes, such as Firefox's `SHORTCUTURL`. Names are
upper-cased and can't replace the fields above. Any other unknown key is an error.

## Flat layout

Instead of nesting, a file can list `bookmarks` and give each one a `folder` path. Folders
are created in the order their paths first appear, and `toolbar_folder` names the top-level
folder that goes on the toolbar. This is often easier to edit, especially in TOML.

```yaml title="flat.yaml"
--8<-- "tests/usage/files/flat.yaml"
```

This builds the same bookmarks as the nested example above, except for the separator: the
flat layout has none. Folder titles can't contain `/`. A file uses either `items` or
`bookmarks`, never both.

## Settings

| Key | Default | Meaning |
| --- | --- | --- |
| `title` | `Bookmarks` | Title of the built HTML file |
| `output` | next to the source, as `.html` | Where `bmac build` writes, relative to this file |
| `root` | none | Wrap everything in one folder with this title |
| `allow_schemes` | `[]` | Extra URL schemes to accept, besides http, https, ftp, file, mailto and about |
| `allow_duplicates` | `false` | Report duplicate URLs as warnings instead of errors |

## What the build produces

```html title="bookmarks.html"
--8<-- "tests/usage/files/bookmarks.html"
```

The output is deterministic: building the same file twice gives the same bytes, and nothing
is added that the source doesn't hold, such as the current date.

## Splitting into several files

An entry `include: other.yaml` is replaced by the `items` of that file, read relative to the
including file. Included files can include others, and any text format can include any
other (YAML, TOML, JSON). An included file holds only `items` and an optional `title`.

=== "bookmarks.yaml"

    ```yaml
    --8<-- "tests/usage/files/split/bookmarks.yaml"
    ```

=== "python.yaml"

    ```yaml
    --8<-- "tests/usage/files/split/python.yaml"
    ```

Together they describe exactly the bookmarks of the single-file example. Errors inside an
included file are reported at the `include` entry, with the file name and the path inside it;
include cycles and missing files are errors too.
