# Changelog

What changed in each release, for people who use bmac. The changes for the next release are in [changes](https://github.com/valentincalomme/bmac/tree/main/changes).

<!-- towncrier release notes start -->

## 0.1.1 (2027-01-02)

### Added

- Add recordings of the terminal to the README and the guides, which show what each command does. ([#112](https://github.com/valentincalomme/bmac/pull/112))
- Add a guide that builds bookmarks from a [fiche](https://github.com/valentincalomme/fiche) collection. ([#101](https://github.com/valentincalomme/bmac/pull/101))

### Changed

- Say in the docstrings when each error is raised, and which functions need an extra such as `bmac[links]`. ([#107](https://github.com/valentincalomme/bmac/pull/107))


## 0.1.0 (2027-01-01)

### Added

- Add `rules` to folders. A folder follows the rules around it, and replaces those that it names. ([#94](https://github.com/valentincalomme/bmac/pull/94))
- Add `allow_urls` and `block_urls` under `rules`, which accept or refuse URLs by pattern, such as `example.org`, `github.com/acme` or `*?*token=*`. ([#83](https://github.com/valentincalomme/bmac/pull/83))
- Add `require` under `rules`, which makes a description, tags or both obligatory for every bookmark. ([#87](https://github.com/valentincalomme/bmac/pull/87))
- Add `duplicates_ignore` under `rules`, which finds duplicates that only differ in `http`, `www.`, a slash at the end, the part after `#`, or tracking such as `utm_source`. ([#89](https://github.com/valentincalomme/bmac/pull/89))
- Add patterns to `include`, such as `links/*.yaml`, which include every file that matches.
- Add `as_folder: true` next to `include`, which turns the included file into a folder with the title of that file.
- Add support for `include` of files with their own `output`, `root` and `rules`. These count only in the file that you build.
- Add support for flat lists in `include`. A file with `bookmarks` can now be a part of another file, brings its own folders, and is named in errors.
- Add `--merge` to `bmac build` and `bmac check`, which puts several bookmark files in one HTML file.
- Add `--urls` to `bmac fmt`, which writes every URL as a browser does, such as `https://example.org/` for `https://Example.org:443`. ([#88](https://github.com/valentincalomme/bmac/pull/88))
- Add `bmac skill`, which writes instructions for AI agents to your project. `bmac --help` also says where they are in the package.

### Changed

- Move `allow_duplicates` and `allow_schemes` to `duplicates` and `schemes`, under `rules`. Duplicates can now be allowed without a warning, and `schemes: [https]` accepts nothing but https. ([#75](https://github.com/valentincalomme/bmac/pull/75))
- Treat URLs that a browser opens as the same page as duplicates, such as `https://Example.org:443` and `https://example.org/`. A different spelling was a warning at most, and is now an error by default. ([#80](https://github.com/valentincalomme/bmac/pull/80))

### Fixed

- Fix the place of duplicates and other problems in a flat file. Messages now count the entries of its list. ([#98](https://github.com/valentincalomme/bmac/pull/98))
- Fix the command that `bmac check` suggests, which left out `--output` and `--root`. ([#99](https://github.com/valentincalomme/bmac/pull/99))
- Fix the place of duplicates and other problems in included files. Messages now name the file, and count its own entries.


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
