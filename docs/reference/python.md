# Use it from Python

Everything the command line does is available from Python. The models are immutable [Pydantic](https://docs.pydantic.dev) models, and every format reads into and writes from them. This page has examples. [The Python reference](api.md) lists every name, with its parameters and fields.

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

To leave out invalid bookmarks instead of raising an error, give a function that gets the `Issue` of each. This only works for browser exports:

```python
--8<-- "tests/usage/test_library.py:skip"
```

Chrome's own `Bookmarks` file has no extension, so name its format. The names are `yaml`, `toml`, `json`, `html` and `chrome-json`:

```python
--8<-- "tests/usage/test_library.py:chrome"
```

## Compare two collections

```python
--8<-- "tests/usage/test_library.py:diff"
```

A `Change` has a `kind`, `url` and `title`, and the folder or title `before` and `after`. As text, it is the line that `bmac diff` prints.

## Put everything in one folder

```python
--8<-- "tests/usage/test_library.py:folder"
```

`write_file` doesn't use the settings `root` and `output` of the bookmark file. Only the command line does.

## Work with text instead of files

Each format has `read` and `write`. For YAML, TOML and JSON, `icons` and `dates` say what to keep when writing:

```python
--8<-- "tests/usage/test_library.py:text"
```

To choose the format by the name of a file, use `reader_for` and `writer_for`. They don't open the file:

```python
--8<-- "tests/usage/test_library.py:by_name"
```

Only `read_file` can follow an `include`, because text has no folder to look in.

`format_yaml` gives YAML text [one layout](../guides/writing.md#keep-the-layout-the-same). `urls=True` also rewrites the URLs:

```python
--8<-- "tests/usage/test_library.py:format"
```

## Find dead links

```python
--8<-- "tests/usage/test_library.py:links"
```

lychee prints what it finds. `check_links` doesn't check the bookmarks themselves, so call `check` first.

## Handle errors

Reading raises `ValidationError` with every problem found, each with its path:

```python
--8<-- "tests/usage/test_library.py:errors"
```

`check` only gets the bookmarks, and not the files that they came from. So if a file includes others, it counts the entries of the whole list. `bmac validate` names the file.
