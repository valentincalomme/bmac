# From your browser to a repository

In this tutorial, you take the bookmarks from your browser, turn them into a text file, and keep that file in a repository where others can propose changes. You need [bmac](index.md#install-bmac), and a Git repository to put the file in.

## 1. Export your bookmarks

Open the bookmark manager of your browser and export your bookmarks. You get an HTML file, called `exported.html` here. This one has a single bookmark:

```html title="exported.html"
--8<-- "tests/usage/files/exported.html"
```

## 2. Turn them into YAML

```console
$ bmac convert exported.html imported.yaml --strip-dates
wrote imported.yaml
```

`--strip-dates` leaves out when you added each bookmark, which makes the file easier to read:

```yaml title="imported.yaml"
--8<-- "tests/usage/files/imported.yaml"
```

From now on, this is the file you edit. If your bookmarks have duplicates or empty folders, `convert` mentions them, and the next step refuses them until you clean them up.

## 3. Build it

```console
$ bmac build imported.yaml
wrote imported.html
```

Build it again, and nothing happens. The same source always gives the same HTML, so Git only shows real changes:

```console
$ bmac build imported.yaml
imported.html is up to date
```

Commit both files. People who only want the bookmarks can then download the HTML, without installing anything.

## 4. Build with every commit

Someone will edit the YAML and forget to build. A git hook does it for them. The hooks look for a file called `bookmarks.yaml`, so rename yours, or [tell them its name](../guides/automate.md#use-other-file-names). Then add this file:

```yaml title=".pre-commit-config.yaml"
--8<-- "tests/usage/files/pre-commit-config.yaml:1:5"
```

Turn it on with `prek install`, or with `pre-commit install`.

## 5. Check pull requests

Not everyone installs hooks, so let GitHub check it as well:

```yaml title=".github/workflows/bookmarks.yml"
--8<-- "tests/usage/files/workflow.yml"
```

A pull request with a mistake, or with HTML that is out of date, now fails.

## 6. Import the result

Import the HTML in your browser. Browsers never merge an import with the bookmarks you have, so delete the old ones first. [Update your browser](../guides/updating.md) shows how to make that one step, and how to see beforehand what changes.

## Where next

- [Write bookmarks](../guides/writing.md) explains tags, descriptions and settings.
- [Use several files](../guides/several-files.md) lets each team keep its own part.
- [Use hooks and CI](../guides/automate.md) has the other hooks, and other file names.
