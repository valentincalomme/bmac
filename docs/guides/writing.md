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

## Accept what bmac refuses

Some bookmarks are unusual on purpose. The `rules` at the top of the file make room for them:

```yaml
rules:
  duplicates: warning
  schemes: [http, https, gopher]
```

`duplicates` turns the error about a URL that appears twice into a warning. With `allow`, bmac says nothing about it.

`schemes` lists every kind of URL that you accept, so name the usual ones too. This also works the other way around: `schemes: [https]` refuses everything but https.

## Choose where the HTML goes

`team.yaml` becomes `team.html` in the same folder. To change that, add `output: site/team.html`, relative to the bookmark file.
