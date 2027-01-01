# Use links that you keep with fiche

[fiche](https://valentincalomme.github.io/fiche/) checks lists of records in plain files. If your links are already such a list, for example because your website shows them, you don't have to write them twice. A few lines of Python turn them into bookmarks for the browser.

You don't need fiche for bookmarks alone. bmac [checks its own files](rules.md), and those can have nested folders in the order that you want.

## Start from a collection

This describes a link, and says which file has them:

```python title="data.py"
--8<-- "tests/usage/files/fiche/data.py"
```

```yaml title="links.yaml"
--8<-- "tests/usage/files/fiche/links.yaml"
```

## Build the bookmarks

Install both with `uv add bmac fiche`. This script makes a [flat list](organizing.md) of the links, in which the category is the folder:

```python title="build.py"
--8<-- "tests/usage/files/fiche/build.py"
```

Run it with `uv run python build.py`, and import `bookmarks.html` in [your browser](updating.md). It has a folder `Python` with a folder `Tooling` in it, and a folder `Documentation`. They are in the order in which the categories first appear.

fiche stops the script when a record is wrong, such as a link without a category. bmac then checks the collection, for example for two URLs that open the same page.

## Change what goes in

- **Only some links:** filter them, with `if "internal" not in link.tags` at the end of the list.
- **More fields:** add any [key of a bookmark](../reference/format.md#entries), such as `description`.
- **Rules:** add `rules` next to `title`, as you would [in a file](rules.md).
