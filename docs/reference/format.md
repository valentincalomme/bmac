# File format

A bookmark file is YAML, TOML or JSON. [Write bookmarks](../guides/writing.md) explains it step by step.

## Settings

These keys are at the top level of the file.

| Key | Default | Meaning |
| --- | --- | --- |
| `title` | `Bookmarks` | The title of the HTML file |
| `output` | next to the source, as `.html` | Where `bmac build` writes, relative to this file |
| `root` | none | Put everything in one folder with this title |
| `rules` | | What the file may contain, see [Rules](#rules) |
| `items` | | Bookmarks, folders and separators, in order |
| `bookmarks` | | A flat list, instead of `items` |
| `toolbar_folder` | none | With `bookmarks`, the folder at the top level that goes on the bookmarks bar |

`output`, `root` and `rules` count only in the file that you build. They do nothing [when another file includes this one](../guides/several-files.md#build-a-part-by-itself).

## Rules

These keys go under `rules`. [Set rules](../guides/rules.md) shows them in use, and [Validation](validation.md) lists everything that bmac checks.

| Key | Default | Meaning |
| --- | --- | --- |
| `duplicates` | `error` | What to do with a URL that appears twice: `error`, `warning`, or `allow` to say nothing |
| `duplicates_ignore` | `[]` | Differences between URLs that don't count: `http`, `www`, `trailing_slash`, `fragment` and `tracking`. [The guide](../guides/rules.md#find-more-duplicates) explains each |
| `schemes` | http, https, ftp, file, mailto and about | Every URL scheme to accept. Your list replaces the default |
| `allow_urls` | `[]` | If there are any, every URL has to match one of these [patterns](#url-patterns) |
| `block_urls` | `[]` | No URL may match one of these patterns, not even one that `allow_urls` accepts |
| `require` | `[]` | What every bookmark needs besides a title and a URL: `description`, `tags` or both |

### URL patterns

A pattern is `scheme://host:port/path?query`, and only the host is needed. What you leave out can be anything.

| Pattern | What it matches |
| --- | --- |
| `example.org` | Every page of that host and its subdomains |
| `*.example.org` | Only its subdomains |
| `github.com/acme` | `/acme` and everything below it, but not `/acme-old` |
| `github.com/*/issues` | `*` stands for any text |
| `http://example.org` | Only http |
| `example.org:8443` | Only that port |
| `"*?*token=*"` | Every host, with `token=` in the query |

YAML needs the quotes when a pattern starts with `*`.

Capitals matter in the path and the query, but not in the host. Each URL is compared in the form that a browser makes of it, as for [duplicates](validation.md#the-same-url-written-differently). A URL that has no host, such as `mailto:`, is not compared. Use `schemes` for those.

## Entries

The shape of an entry decides what it is.

| Entry | What it is | Keys |
| --- | --- | --- |
| Mapping with `url` | Bookmark | `title`, `url`, and optionally `tags`, `description`, `add_date`, `last_modified`, `icon`, `attrs` |
| Mapping with `items` | Folder | `title`, `items`, and optionally `toolbar`, `description`, `add_date`, `last_modified`, `attrs` |
| `Title: url` | Bookmark | Short for one with only a title and a URL |
| `include: other.yaml` | The bookmarks and folders of that file, or one folder with them | Optionally `as_folder: true` |
| `include: links/*.yaml` | The same for [every file that matches](../guides/several-files.md#include-every-file-in-a-folder) | Optionally `as_folder: true` |
| `---` | Separator | |

In a flat list, a bookmark can also have a `folder`, such as `Python/Tooling`.

`attrs` holds attributes that only one browser knows, such as `SHORTCUTURL` in Firefox. Their names become upper case. They can't replace the keys above, or have spaces, quotes, `<`, `>`, `/` or `=`. Any other unknown key is an error.

## The HTML

`bmac build` writes the format that every browser imports. This is the [example of the quick start](../start/index.md#write-some-bookmarks):

```html title="bookmarks.html"
--8<-- "tests/usage/files/bookmarks.html"
```

The same source always gives the same bytes. Nothing is added that the source doesn't have, such as the date of the build.
