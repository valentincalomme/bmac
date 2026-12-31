# Importing from a browser

Start from what you already have: export your bookmarks from the browser as HTML, then
convert the export to YAML.

```sh
--8<-- "tests/usage/files/commands.sh:convert"
```

Reading an export keeps titles, URLs, folders, separators, descriptions, tags, dates, icons
and the toolbar flag. Other attributes are kept in `attrs`. Favicons are dropped unless you
pass `--keep-icons`, because they make the file large and hard to read.

Building the converted file again gives HTML that imports the same, but not the same bytes as the
browser wrote: spaces and the order of attributes can differ.

`convert` reports anything `build` would reject, such as duplicate URLs or empty folders,
without failing, so you can clean them up or relax them with the `allow_*` settings.

## From Chrome's profile folder

Chrome (and other Chromium-based browsers) keeps bookmarks in a JSON file called `Bookmarks`
in the profile folder, for example `~/.config/google-chrome/Default/Bookmarks` on Linux. bmac
can read it directly, without an HTML export. The file has no extension, so name the format:

```sh
--8<-- "tests/usage/files/commands.sh:chrome"
```

The bookmarks bar becomes the toolbar folder; "Other bookmarks" and "Mobile bookmarks" become
top-level folders, left out when empty. Chrome's internal ids, GUIDs and last-used dates are
not kept. Copy the file somewhere else first if Chrome is running.

## Updating an import

Browsers import a file next to your existing bookmarks; they never merge. Before
re-importing, `bmac diff last-import.html bookmarks.yaml` shows what will change
(see [diff](cli.md#diff)). To update, delete
the previously imported bookmarks and import the new file. Building with `--root "Name"`
(or `root: Name` in the file) puts everything in one folder, which makes that one delete.
