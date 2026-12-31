# bmac

![Logo of bmac: a box with code on the front, filled with coloured bookmarks](assets/logo.png){ width="180" }

**Bookmarks as code.** Keep your bookmarks in a YAML file you can diff, review and share,
validate them, and build one HTML file that Chrome, Firefox, Safari, Edge or Brave can import.

```yaml title="bookmarks.yaml"
--8<-- "tests/usage/files/bookmarks.yaml"
```

```sh
bmac build bookmarks.yaml   # writes bookmarks.html, ready to import
```

## Why

Browser bookmark managers can't be reviewed, diffed or shared as a team asset. The only
format every browser imports is the Netscape bookmark HTML file, which has no formal spec
and is unpleasant to edit by hand. bmac treats that file as a build artifact: you edit text,
bmac checks it and produces the HTML.

## Install

```sh
uv tool install bmac
# or: pipx install bmac
```

bmac runs on Python 3.11 to 3.15. Optional extras: `bmac[toml]` to write TOML,
`bmac[links]` for dead-link checking.

## Where next

- [Writing bookmarks](authoring.md): the file format.
- [Command line](cli.md): `build`, `check`, `validate`, `convert`, `diff`, `links`.
- [Hooks and CI](workflows.md): keep a repository's bookmarks valid and built.
- [Python API](python.md): use bmac as a library.
- [Contributing](contributing/index.md): report a problem, or help to build bmac.

!!! note "Every example is tested"
    The examples on this site are included from `tests/usage/` in the repository and
    run by the test suite, so they can't drift from what bmac really does.
