# Import from a browser

You don't have to start from nothing. Export your bookmarks as HTML in the bookmark manager of your browser, and convert the file:

```console
$ bmac convert exported.html imported.yaml
wrote imported.yaml
```

The extension of the second file decides the format, so `imported.toml` and `imported.json` work too. If the file already exists, bmac leaves it alone, unless you add `--force`.

## Decide what to keep

Titles, URLs, folders, separators, descriptions, tags, dates and the bookmarks bar are kept. What only one browser knows goes in `attrs`.

- Icons are left out, because they make the file large and hard to read. Keep them with `--keep-icons`.
- Dates are kept. Leave them out with `--strip-dates`.

If you build the converted file, a browser imports the same bookmarks. The HTML isn't identical to the export, as spaces and the order of attributes can differ.

## Clean up

An export can hold bookmarks that bmac can't read, for example without a full URL. `convert` then lists all of them and stops. Correct them in the browser, or leave them out with `--on-error skip`, which shows a warning for each.

An old collection often has duplicates and empty folders. `convert` mentions them, but still writes the file. `bmac build` refuses it until you fix them, or [allow them](writing.md#accept-what-bmac-refuses).

## Read Chrome's own file

Chrome, and browsers that are built on it, keep bookmarks in a file called `Bookmarks` in the folder of your profile. On Linux that is `~/.config/google-chrome/Default/Bookmarks`. bmac can read it without an export. It has no extension, so name the format:

```console
$ bmac convert --from chrome-json Bookmarks from-chrome.yaml
wrote from-chrome.yaml
```

If Chrome is running, copy the file somewhere else first.

The bookmarks bar becomes the toolbar folder. "Other bookmarks" and "Mobile bookmarks" become folders at the top level, unless they are empty. The ids that Chrome uses, and the dates on which you last opened a bookmark, are left out.
