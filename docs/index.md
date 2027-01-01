---
title: bmac
hide:
  - navigation
  - toc
  - path
---

<div class="hero" markdown>

![Logo of bmac: a box with code on the front, filled with coloured bookmarks](assets/logo.png)

# bmac

**Bookmarks as code.** Write your bookmarks in a text file, and build one HTML file that Chrome, Firefox, Safari, Edge and Brave can import.

[Get started](start/index.md){ .md-button .md-button--primary }
[Guides](guides/index.md){ .md-button }

</div>

You write this:

```yaml title="bookmarks.yaml"
--8<-- "tests/usage/files/bookmarks.yaml"
```

And bmac checks it, makes the file that your browser imports, and shows what changed since the last time:

--8<-- "README.md:demo"

## What it does

<div class="grid cards" markdown>

- :lucide-git-compare:{ .lg .middle } **Makes bookmarks reviewable**

    ---

    A browser can't show who changed a bookmark, or let a team review it. A text file in a repository can.

    [Write bookmarks](guides/writing.md)

- :lucide-import:{ .lg .middle } **Starts from what you have**

    ---

    Convert the export of any browser, or read the file that Chrome keeps in your profile.

    [Import from a browser](guides/importing.md)

- :lucide-list-checks:{ .lg .middle } **Finds mistakes**

    ---

    Duplicates, empty folders, unknown keys and unusable URLs are reported with the place where they are. You decide what else is refused.

    [Set your own rules](guides/rules.md)

- :lucide-refresh-cw:{ .lg .middle } **Stays up to date**

    ---

    A git hook builds the HTML with each commit, and a GitHub Action fails when someone forgot.

    [Use hooks and CI](guides/automate.md)

- :lucide-diff:{ .lg .middle } **Shows what changed**

    ---

    See what was added, removed, moved or renamed since the last time you imported.

    [Update your browser](guides/updating.md)

- :lucide-code:{ .lg .middle } **Works from Python**

    ---

    Everything that the commands do is also a typed function.

    [Use it from Python](reference/python.md)

</div>

## Where to start

- **New here?** The [quick start](start/index.md) is one file and one command. The [tutorial](start/tutorial.md) goes from the bookmarks in your browser to a repository that a team can share.
- **Something to do?** Each [guide](guides/index.md) answers one question.
- **Looking something up?** The [reference](reference/index.md) has every command, key and rule.
- **Want to help?** [Contributing](contributing/index.md) explains how to report a problem or change something.

## Every example runs

The files on this site are kept in `tests/usage`, and included when the site is built. The test suite also runs the commands on each page from top to bottom, and compares what they print. An example that stops working fails a test.
