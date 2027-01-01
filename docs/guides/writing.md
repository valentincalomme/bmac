# Write bookmarks

A bookmark file has a title, some settings, and a list of `items`. A folder has `items` of its own. Everything stays in the order you write it.

=== "YAML"

    ```yaml title="bookmarks.yaml"
    --8<-- "tests/usage/files/bookmarks.yaml"
    ```

=== "TOML"

    ```toml title="bookmarks.toml"
    --8<-- "tests/usage/files/bookmarks.toml"
    ```

=== "JSON"

    ```json title="bookmarks.json"
    --8<-- "tests/usage/files/bookmarks.json"
    ```

These three files describe the same bookmarks, so pick the format you like. To write TOML with `bmac convert`, install `bmac[toml]`. Reading it needs nothing extra.

## Add a bookmark

Most bookmarks are only a title and a URL, so one line is enough:

```yaml
- Pydantic: https://docs.pydantic.dev
```

Write it in full when you want to add tags or a description:

```yaml
- title: Ruff
  url: https://docs.astral.sh/ruff
  tags: [python, lint]
  description: Linter and formatter
```

You never say what kind of entry something is. With a `url` it is a bookmark, and with `items` it is a folder. The [file format](../reference/format.md) lists every key.

## Put a folder on the bookmarks bar

Add `toolbar: true` to a folder at the top level. Only one folder can have it.

## Keep the layout the same

When several people edit a file, everyone indents it in another way. `bmac fmt` gives a YAML file one layout, and keeps the comments, the quotes and the order. It needs `bmac[fmt]`.

=== "Before"

    ```yaml title="untidy.yaml"
    --8<-- "tests/usage/files/untidy.yaml"
    ```

=== "After"

    ```yaml title="untidy.yaml"
    --8<-- "tests/usage/files/tidy.yaml"
    ```

<img alt="A terminal, where bmac fmt gives untidy.yaml one layout and keeps its comment" src="../assets/recordings/fmt.gif">

With `--check`, it only says what would change:

```console
$ bmac fmt --check untidy.yaml
untidy.yaml would change; run: bmac fmt untidy.yaml
$ bmac fmt untidy.yaml
formatted untidy.yaml
$ bmac fmt untidy.yaml
nothing to format
```

A [hook](automate.md#build-with-every-commit) can do this with every commit.

## Switch to another format

`bmac convert` also works between YAML, TOML and JSON:

```console
$ bmac convert bookmarks.yaml switched.json
wrote switched.json
```

Your bookmarks and settings stay the same, but the way you wrote them doesn't:

- Comments are lost.
- Files that you [include](several-files.md) become part of the new file.
- A [flat list](organizing.md#use-a-flat-list) becomes nested folders.

## Decide what is accepted

bmac refuses some bookmarks, such as a URL that appears twice. [Set rules](rules.md) shows how to allow them, or how to be stricter, for example with https only.

## Choose where the HTML goes

`team.yaml` becomes `team.html` in the same folder. To change that, add `output: site/team.html`, relative to the bookmark file.
