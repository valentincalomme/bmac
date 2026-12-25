# Python API

Everything the command line does is available from Python. The models are immutable
[Pydantic](https://docs.pydantic.dev) models, and every format reads into and writes from them.

## Validate and build a file

```python
--8 < --"tests/usage/test_library.py:build"
```

## Build bookmarks in code

```python
--8 < --"tests/usage/test_library.py:model"
```

Models are frozen; change one by making a copy:

```python
--8 < --"tests/usage/test_library.py:immutable"
```

## Import a browser export

```python
--8 < --"tests/usage/test_library.py:import"
```

## Handle errors

Reading raises `ValidationError` with every problem found, each with its path:

```python
--8 < --"tests/usage/test_library.py:errors"
```

## Reference

| Name | What it is |
| --- | --- |
| `BookmarkFile`, `Folder`, `Bookmark`, `Separator` | The model |
| `read_file`, `write_file` | Read or write any supported format, chosen by extension |
| `YamlFormat`, `TomlFormat`, `JsonFormat`, `HtmlReader`, `HtmlWriter` | The individual formats |
| `read_file(path, "chrome-json")` | Reads Chrome's `Bookmarks` file, which has no extension |
| `check` | Collection-wide rules; returns `Issue`s with a path, message and `Severity` |
| `check_links` | Run deadlink on files; returns its exit code (needs `bmac[links]`) |
| `wrap_in_folder` | Put every top-level item in one folder |
| `BmacError`, `FormatError`, `ValidationError`, `UnsupportedFormatError`, `MissingToolError` | Errors |
