# Use it from Python

Everything the command line does is available from Python. The models are immutable [Pydantic](https://docs.pydantic.dev) models, and every format reads into and writes from them.

## Validate and build a file

```python
--8<-- "tests/usage/test_library.py:build"
```

## Build bookmarks in code

```python
--8<-- "tests/usage/test_library.py:model"
```

Models are frozen; change one by making a copy:

```python
--8<-- "tests/usage/test_library.py:immutable"
```

## Check with other rules

`rules` belong to the file, but you can also set them in code. This checks many files with the same rules, without changing them:

```python
--8<-- "tests/usage/test_library.py:rules"
```

## Import a browser export

```python
--8<-- "tests/usage/test_library.py:import"
```

## Handle errors

Reading raises `ValidationError` with every problem found, each with its path:

```python
--8<-- "tests/usage/test_library.py:errors"
```

`check` only gets the bookmarks, and not the files that they came from. So if a file includes others, it counts the entries of the whole list. `bmac validate` names the file.

## Reference

| Name | What it is |
| --- | --- |
| `BookmarkFile`, `Folder`, `Bookmark`, `Separator` | The model; `Item` is any of the last three |
| `Rules` | What a `BookmarkFile` may contain, in its `rules` |
| `read_file`, `write_file` | Read or write any supported format, chosen by extension |
| `reader_for`, `writer_for` | The reader or writer that a path's extension selects |
| `YamlFormat`, `TomlFormat`, `JsonFormat`, `HtmlReader`, `HtmlWriter` | The individual formats |
| `read_file(path, on_skip=...)` | Leaves invalid bookmarks out of a browser export, and calls your function with the `Issue` of each |
| `read_file(path, "chrome-json")` | Reads Chrome's `Bookmarks` file, which has no extension |
| `check` | Collection-wide rules; returns `Issue`s with a path, message and `Severity` |
| `check_links` | Run lychee on the bookmarks in files; returns its exit code (needs `bmac[links]`) |
| `diff` | Compare two collections by URL; returns `Change`s with a `ChangeKind` |
| `format_yaml` | Rewrites YAML text in one fixed layout, with its comments, and with `urls=True` also each URL as a browser writes it (needs `bmac[fmt]`) |
| `wrap_in_folder` | Put every top-level item in one folder |
| `BmacError`, `FormatError`, `ValidationError`, `UnsupportedFormatError`, `MissingToolError` | Errors |
