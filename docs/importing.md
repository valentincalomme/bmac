# Importing from a browser

Start from what you already have: export your bookmarks from the browser as HTML, then
convert the export to YAML.

```sh
--8<-- "tests/usage/files/commands.sh:convert"
```

Reading an export keeps titles, URLs, folders, separators, descriptions, tags, dates, icons
and the toolbar flag. Other attributes are kept in `attrs`. Favicons are dropped unless you
pass `--keep-icons`, because they make the file large and hard to read.

`convert` reports anything `build` would reject, such as duplicate URLs or empty folders,
without failing, so you can clean them up or relax them with the `allow_*` settings.

## Updating an import

Browsers import a file next to your existing bookmarks; they never merge. Before
re-importing, `bmac diff last-import.html bookmarks.yaml` shows what will change
(see [diff](cli.md#diff)). To update, delete
the previously imported bookmarks and import the new file. Building with `--root "Name"`
(or `root: Name` in the file) puts everything in one folder, which makes that one delete.
