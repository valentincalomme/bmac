# Import from a browser

You don't have to start from nothing. Export your bookmarks as HTML in the bookmark manager of your browser, and convert the file:

```console
$ bmac convert exported.html imported.yaml
wrote imported.yaml
```

<img alt="A terminal, where bmac convert turns an export without dates into a short YAML file" src="../assets/recordings/convert.gif">

The extension of the second file decides the format, so `imported.toml` and `imported.json` work too. If the file already exists, bmac leaves it alone, unless you add `--force`.

## Decide what to keep

Titles, URLs, folders, separators, descriptions, tags, dates and the bookmarks bar are kept. What only one browser knows goes in `attrs`.

- Icons are left out, because they make the file large and hard to read. Keep them with `--keep-icons`.
- Dates are kept. Leave them out with `--strip-dates`.

Two things are corrected without a message. An attribute with a damaged name is left out, and so is one on a folder that only fits a bookmark, such as tags. Dates in milliseconds or microseconds, which some browsers write, become ordinary dates.

If you build the converted file, a browser imports the same bookmarks. The HTML isn't identical to the export, as spaces and the order of attributes can differ.

## Clean up

An export can hold bookmarks that bmac can't read, for example without a full URL. `convert` then lists all of them and stops. Correct them in the browser, or leave them out with `--on-error skip`, which shows a warning for each:

```console
$ bmac convert untidy-export.html cleaned.yaml
untidy-export.html: error: items[1].url: URL 'docs.example.org' has no scheme, for example https://
$ bmac convert untidy-export.html cleaned.yaml --on-error skip
untidy-export.html: warning: items[1].url: URL 'docs.example.org' has no scheme, for example https:// (skipped)
wrote cleaned.yaml
```

`--on-error skip` only works for the export of a browser, or for Chrome's own file. In your own files, correct the mistake.

An old collection often has duplicates and empty folders. `convert` mentions them, but still writes the file. Their numbers count the entries of the new file, without those that were skipped. `bmac build` refuses the file until you fix them, or [allow the duplicates](rules.md#allow-duplicates).

Firefox can also export smart folders such as "Recent Tags", whose URLs start with `place:`. They only work in Firefox, so remove them, or [accept that scheme](rules.md#choose-the-kinds-of-urls).

If bmac says that it found no bookmark list, the HTML file isn't an export of bookmarks.

## Read Chrome's own file

Chrome, and browsers that are built on it, keep bookmarks in a file called `Bookmarks` in the folder of your profile. On Linux that is `~/.config/google-chrome/Default/Bookmarks`. bmac can read it without an export. It has no extension, so name the format:

```console
$ bmac convert --from chrome-json Bookmarks from-chrome.yaml
wrote from-chrome.yaml
```

If Chrome is running, copy the file somewhere else first.

The bookmarks bar becomes the toolbar folder. "Other bookmarks" and "Mobile bookmarks" become folders at the top level, unless they are empty. The ids that Chrome uses, and the dates on which you last opened a bookmark, are left out.
