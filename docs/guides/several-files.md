# Use several files

One file gets long, and a team wants to look after its own part. So a file can include others, and you build them together. Which way fits depends on what you want:

| You want | Use |
| --- | --- |
| One list from the files that you name | [`include`](#include-another-file) |
| A folder for each file | [`as_folder`](#use-one-file-per-folder) |
| Every file in `links`, also the ones that you add later | [A pattern, such as `links/*.yaml`](#include-every-file-in-a-folder) |
| A flat list, for example in TOML, as one of the files | [`include`, with its own folders](#include-a-flat-list) |
| Separate HTML for one of the parts too | [A part with its own settings](#build-a-part-by-itself) |
| To combine a few files just once | [`--merge`](#merge-files-without-a-main-file) |

They work together. For example, a pattern can give a folder for each file, and each of those files can have its own HTML.

## Include another file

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

<img alt="A terminal, where bmac builds a file that includes another, and says that the HTML is up to date the second time" src="../assets/recordings/build.gif">

The path is relative to the file that has the `include`. An included file can include others, and can be YAML, TOML or JSON, whatever the main file is. It can also have [settings of its own](#build-a-part-by-itself).

## Use one file per folder

Add `as_folder: true`, and the file becomes a folder with the `title` of that file:

=== "bookmarks.yaml"

    ```yaml
    --8<-- "tests/usage/files/folders/bookmarks.yaml"
    ```

=== "python.yaml"

    ```yaml
    --8<-- "tests/usage/files/folders/python.yaml"
    ```

This gives the folder Python with two bookmarks, and Python Package Index after it. The folder has only a title. To give it a description or put it on the bookmarks bar, write the folder in the main file, with the `include` in its `items`.

## Include every file in a folder

Use a pattern, and a new file is included as soon as it is there:

=== "bookmarks.yaml"

    ```yaml
    --8<-- "tests/usage/files/pattern/bookmarks.yaml"
    ```

=== "links/python.yaml"

    ```yaml
    --8<-- "tests/usage/files/pattern/links/python.yaml"
    ```

=== "links/web.yaml"

    ```yaml
    --8<-- "tests/usage/files/pattern/links/web.yaml"
    ```

This gives one list with all three bookmarks. To get the folders Python and Web instead, add `as_folder`, as for [a single file](#use-one-file-per-folder):

```yaml
--8<-- "tests/usage/files/pattern/folders.yaml"
```

| Pattern | What it matches |
| --- | --- |
| `links/*.yaml` | Every YAML file in `links` |
| `links/**/*.yaml` | Also those in folders inside `links`, at any depth |
| `team-?.yaml` | One character in place of the question mark |
| `[ab]*.yaml` | Names that start with a or b |

### Order and exceptions

The files are in the order of their paths, with capitals before small letters. For another order, number them, as in `01-python.yaml`, or write an `include` for each. The file with the pattern and hidden files are left out. A pattern that matches nothing is an error, because it is most likely a typing mistake.

YAML needs quotes around a pattern that starts with `*` or `[`.

## Include a flat list

A [flat list](organizing.md#use-a-flat-list) can be a part too, for example a TOML file that someone keeps sorted:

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

## Build a part by itself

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
| `rules`, also on a folder | The same. The main file decides for the whole collection |
| `title` | Used only with [`as_folder`](#use-one-file-per-folder) |

So if `python.yaml` accepts an extra URL scheme in its `rules`, the main file has to accept it too. It can do that for [only the folder with the `include`](rules.md#rules-and-included-files).

## Merge files without a main file

To put separate files in one HTML file just once, name them on the command line and add `--merge`:

=== "work.yaml"

    ```yaml
    --8<-- "tests/usage/files/merge/work.yaml"
    ```

=== "home.yaml"

    ```yaml
    --8<-- "tests/usage/files/merge/home.yaml"
    ```

```console
$ bmac build --merge merge/work.yaml merge/home.yaml --output all.html
wrote all.html
```

`all.html` has the three bookmarks in one list, in the order in which you name the files. It is the same as building a file with an `include` for each, so a URL that is in both files is an error.

- `--output` is required, because no file is the main one.
- `--root "All"` puts everything in one folder.
- Settings in the files, such as `output` and `rules`, are left out. If you need `rules`, write a main file.

If you do this more than once, a main file is easier: you can review it, and a git hook can build it. To see whether the HTML is still up to date, run `bmac check` with the same options.

## Find a mistake in an included file

You check the main file, and each message leads to the file where the mistake is. Here two teams have the same bookmark:

=== "bookmarks.yaml"

    ```yaml
    --8<-- "tests/usage/files/mistake/bookmarks.yaml"
    ```

=== "python.yaml"

    ```yaml
    --8<-- "tests/usage/files/mistake/python.yaml"
    ```

=== "web.yaml"

    ```yaml
    --8<-- "tests/usage/files/mistake/web.yaml"
    ```

```console
$ bmac validate mistake/bookmarks.yaml
mistake/bookmarks.yaml: error: items[1].include: in web.yaml: items[0].url: duplicate of items[1] in python.yaml
```

Read it from left to right. The second entry of `bookmarks.yaml` includes `web.yaml`, and the first bookmark in there repeats the second one in `python.yaml`. Counting starts at 0. A duplicate of an entry in the file that you build says "in the main file".

### When a file can't be included

These are errors too, with the place of the `include`:

| Problem | What to do |
| --- | --- |
| The file doesn't exist, or no file matches the pattern | Check the path. It starts from the file with the `include` |
| It is a folder | Use a pattern, such as `links/*.yaml` |
| It is HTML, or another format | [Convert it](importing.md) first |
| It has no `items` or `bookmarks` | Add the list, even if it is empty: `items: []` |
| It has no `title`, and you use `as_folder` | Add a `title`, because that becomes the name of the folder |
| Files include each other in a circle | Remove one of the `include` entries. The message shows the circle |

Next to `include`, only `as_folder` is allowed. For a folder with another title or a description, [write the folder yourself](#use-one-file-per-folder).

## Keep the HTML up to date

The git hooks normally run when `bookmarks.yaml` changes. [Make them watch every part](automate.md#watch-files-that-are-included) too.
