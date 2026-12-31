# File format

A bookmark file is YAML, TOML or JSON. [Write bookmarks](../guides/writing.md) explains it step by step.

## Settings

These keys are at the top level of the file.

| Key | Default | Meaning |
| --- | --- | --- |
| `title` | `Bookmarks` | The title of the HTML file |
| `output` | next to the source, as `.html` | Where `bmac build` writes, relative to this file |
| `root` | none | Put everything in one folder with this title |
| `allow_schemes` | `[]` | URL schemes to accept besides http, https, ftp, file, mailto and about |
| `allow_duplicates` | `false` | Report a URL that appears twice as a warning instead of an error |
| `items` | | Bookmarks, folders and separators, in order |
| `bookmarks` | | A flat list, instead of `items` |
| `toolbar_folder` | none | With `bookmarks`, the folder at the top level that goes on the bookmarks bar |

## Entries

The shape of an entry decides what it is.

| Entry | What it is | Keys |
| --- | --- | --- |
| Mapping with `url` | Bookmark | `title`, `url`, and optionally `tags`, `description`, `add_date`, `last_modified`, `icon`, `attrs` |
| Mapping with `items` | Folder | `title`, `items`, and optionally `toolbar`, `description`, `add_date`, `last_modified`, `attrs` |
| `Title: url` | Bookmark | Short for one with only a title and a URL |
| `include: other.yaml` | The `items` of that file, or one folder with them | Optionally `as_folder: true` |
| `---` | Separator | |

In a flat list, a bookmark can also have a `folder`, such as `Python/Tooling`.

`attrs` holds attributes that only one browser knows, such as `SHORTCUTURL` in Firefox. Their names become upper case. They can't replace the keys above, or have spaces, quotes, `<`, `>`, `/` or `=`. Any other unknown key is an error.

## The HTML

`bmac build` writes the format that every browser imports. This is the [example of the quick start](../start/index.md#write-some-bookmarks):

```html title="bookmarks.html"
--8<-- "tests/usage/files/bookmarks.html"
```

The same source always gives the same bytes. Nothing is added that the source doesn't have, such as the date of the build.
