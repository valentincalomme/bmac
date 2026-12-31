---
name: bmac
description: Write, check and build browser bookmarks as code with bmac. Use when working with a bookmark file in YAML, TOML or JSON, a browser's bookmark export, the bmac command or git hooks, or when someone wants to share, clean up or review bookmarks.
---

<!-- Written by `bmac skill`. Run it again after an update of bmac, instead of editing this. -->

# bmac

People write bookmarks in a text file, and bmac builds one HTML file from it that every browser can import. The text file is the source. Never edit the HTML by hand, because the next build replaces it.

This describes the version of bmac that it came with. The full documentation is at <https://valentincalomme.github.io/bmac/>.

## Change bookmarks

1. Find the source. It is often `bookmarks.yaml`, but any name works. The hooks in `.pre-commit-config.yaml` or the workflows may name it.
2. Edit it, and keep the order and comments that are there.
3. Run `bmac validate bookmarks.yaml`, and fix every error.
4. If the repository has the HTML, run `bmac build bookmarks.yaml` with the same options as its hooks or CI, and commit both files.

## Write the file

```yaml
title: Platform Team Bookmarks
rules:
  schemes: [https]
items:
  - title: Python
    toolbar: true
    items:
      - Pydantic: https://docs.pydantic.dev
      - title: Ruff
        url: https://docs.astral.sh/ruff
        tags: [python, lint]
        description: Linter and formatter
      - ---
      - title: "2025"
        url: https://example.org/2025
  - Python Package Index: https://pypi.org
```

- `Title: url` is enough for most bookmarks. Use `title` and `url` to add `tags`, `description` or dates.
- An entry with `url` is a bookmark, one with `items` is a folder, and `---` is a separator. There is no need for `type`.
- Every URL needs its scheme, such as `https://`.
- Unknown keys, empty folders and duplicate URLs are errors. Only one folder can have `toolbar: true`, and it has to be at the top level.
- In the full form, a title that is only a number needs quotes.
- `- include: python.yaml` adds the entries of another file, and `- include: links/*.yaml` those of every file that matches. With `as_folder: true`, each file becomes a folder.
- `bookmarks` instead of `items` is a flat list, where each bookmark has a `folder` such as `Python/Tooling`.

[File format](https://valentincalomme.github.io/bmac/reference/format/) has every key.

## Commands

| Command | What it does |
| --- | --- |
| `bmac validate bookmarks.yaml` | Checks the file, and writes nothing |
| `bmac build bookmarks.yaml` | Checks the file, and writes the HTML next to it, or where `output` says |
| `bmac check bookmarks.yaml` | Fails if the HTML is missing or out of date. Use it in CI |
| `bmac convert exported.html imported.yaml` | Converts a browser's export, or any format to another |
| `bmac diff last-import.html bookmarks.yaml` | Lists what was added, removed, moved or renamed |
| `bmac fmt bookmarks.yaml` | Gives YAML one layout. Needs `bmac[fmt]` |
| `bmac links bookmarks.yaml` | Finds dead links on the internet. Needs `bmac[links]` |
| `bmac skill` | Writes these instructions to `.agents/skills` and `.claude/skills` |

`bmac <command> --help` lists the options. Exit code 1 means that a file needs attention. For `diff`, it means that something changed, which is not a failure.

## Read a message

`bookmarks.yaml: error: items[1].items[0].url: duplicate of items[0]` is about the first entry in the second item of the file. Counting starts at 0. New messages can appear after you fix the first ones, so run `bmac validate` again.

## Ask before you

- Remove one of two duplicates, or a dead link. Only the owner knows which one matters.
- Relax `rules`, for example with `duplicates: allow`, to make an error go away. [Set rules](https://valentincalomme.github.io/bmac/guides/rules/) explains each rule, also for one folder.
- Add `--force` to `bmac convert`. It replaces a file that someone may have edited, and comments are lost.
- Use `--on-error skip`, which leaves invalid bookmarks of an export out.

## More

- [Import from a browser](https://valentincalomme.github.io/bmac/guides/importing/), also from Chrome's own file
- [Update your browser](https://valentincalomme.github.io/bmac/guides/updating/). Browsers add an import next to the earlier one, so the owner has to delete that first
- [Use several files](https://valentincalomme.github.io/bmac/guides/several-files/)
- [Use hooks and CI](https://valentincalomme.github.io/bmac/guides/automate/)
- [Use it from Python](https://valentincalomme.github.io/bmac/reference/python/), with `bmac.read_file`, `bmac.check` and `bmac.write_file`
