# Organize a long file

Deeply nested folders are hard to edit. You can list bookmarks with the path of their folder instead, or [split the file into several](several-files.md).

## Use a flat list

Write `bookmarks` instead of `items`, and give each one a `folder`:

```yaml title="flat.yaml"
--8<-- "tests/usage/files/flat.yaml"
```

A slash makes a folder in a folder, so the title of a folder can't contain one. Folders appear in the order in which you first name them. `toolbar_folder` names the one that goes on the bookmarks bar.

This is often easier in TOML, and in lists that you sort. A flat list has no separators, and a file can't have both `bookmarks` and `items`.

## Split it into several files

[Use several files](several-files.md) shows how a file can include others, and how each of them can become a folder.
