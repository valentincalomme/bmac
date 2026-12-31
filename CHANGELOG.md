# Changelog

What changed in each release, for people who use bmac. The changes for the next release are in [changes](https://github.com/valentincalomme/bmac/tree/main/changes).

<!-- towncrier release notes start -->

## 0.1.0rc0 (2026-12-31)

### Added

- Add bookmarks as code: write them in YAML, TOML or JSON, nested or as a flat list, and split large files with `include`.
- Add `bmac build`, which writes one HTML file that browsers can import, and `bmac check`, which fails when that file is missing or out of date.
- Add `bmac validate`, which finds duplicates, empty folders, unknown keys and unusable URLs, and says where each one is.
- Add `bmac convert`, which turns a browser's HTML export, or Chrome's own `Bookmarks` file, into any of the source formats.
- Add `bmac diff`, which lists the bookmarks that were added, removed, moved or renamed since an earlier file.
- Add `bmac links`, which finds dead links with the optional `links` extra.
- Add `bmac fmt` and the hook `bmac-fmt`, which rewrite YAML in one fixed layout and keep the comments. They need `bmac[fmt]`.
- Add hooks for prek and pre-commit, and a GitHub Action.
- Add `bookmarks.toml` to the files that the hooks look for. They take any other name with `files`.
- Add a typed Python API for everything that the command line does.
- Add the name of the file to each error and warning, so that you know where to look when you check several.
- Add a check for keys that appear twice in a YAML or JSON file, because all but the last would be lost.
- Add a check that stops a build when two sources would write the same HTML file.
- Add a check of the names in `attrs`, so that a bookmark file can't add HTML to the output.
- Add a warning for URLs that lead to the same page but are written differently, such as with capitals in the host.
- Add a warning for bookmarks and folders with a blank title.
- Add a warning when `--root` or `root` takes a folder off the bookmarks bar, because only a folder at the top can be there.
- Add `--force` to `bmac convert`, which otherwise refuses to replace a file that exists.
- Add `--on-error skip` to `bmac convert`, which leaves out invalid bookmarks in a browser export. Without it, all of them are listed at once.
- Add `bmac --version`, and `python -m bmac` as another way to run it.
