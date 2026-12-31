# Changelog

## 0.1.0

First release.

- Write bookmarks in YAML, TOML or JSON, and split large files with `include`.
- `bmac build` writes one HTML file that browsers can import. `bmac check` fails when that
  file is missing or out of date.
- `bmac validate` finds duplicates, empty folders, unknown keys and unusable URLs.
- `bmac convert` turns a browser's HTML export, or Chrome's own `Bookmarks` file, into any of
  the source formats.
- `bmac diff` lists what was added, removed, moved or retitled since an earlier file.
- `bmac links` finds dead links, with the optional `links` extra.
- Hooks for prek and pre-commit, a GitHub Action, and a typed Python API.
