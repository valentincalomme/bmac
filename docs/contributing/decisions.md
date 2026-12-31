# Design decisions

These are the choices that shape bmac, with their reasons and their price. If you disagree with one, open an issue and say what has changed since. Each has a status:

- **Decided** by the maintainer. Changing it needs their agreement first.
- **Working choice**, made while building. A better idea is welcome.

## The file

### Only the title and URL are needed

*Decided.* Most bookmarks are `Title: url` and nothing more, so that is all you write. The kind of an entry follows from its shape. The price is that a mapping with one key can mean two things, so the names of fields, such as `url`, can't be the title of such a short entry.

### Unknown keys are errors

*Working choice.* A typing mistake such as `tag:` would otherwise lose information without a word. Attributes that only one browser knows have a place of their own, `attrs`.

### PyYAML reads the YAML

*Decided.* It is the library that most projects already have. The price is that it drops comments, so `bmac fmt` needs another library.

### ruamel.yaml formats the YAML

*Working choice.* It keeps comments and quotes. Only `bmac fmt` needs it, so it is an extra, `bmac[fmt]`. The two libraries follow different versions of YAML, so `bmac fmt` reads its result again with PyYAML, and leaves the file alone if anything but the layout changed.

## The output

### The same source always gives the same bytes

*Working choice.* `bmac check` compares the built file with what a build would write, and a diff only shows real changes. So the output never holds the time of the build.

### No folder around everything by default

*Decided.* A build has the folders that you wrote, and no others. The price is that you delete an earlier import one item at a time, unless you use `--root`.

### The output goes next to the source

*Decided.* Without `--output` or an `output` setting, `team.yaml` becomes `team.html` in the same folder.

## Dependencies

### Dead links are found by another program

*Decided* for now. deadlink isn't open source, so it is an optional extra, and bmac only starts it. A checker of our own may replace it, see [issue 25](https://github.com/valentincalomme/bmac/issues/25).

### Writing TOML needs an extra

*Working choice.* Python can read TOML by itself, but not write it. Most people only read it, so `tomli-w` is only installed for those who ask.

## Releases

### The wheel is slimmed

*Decided.* `just build` runs [slimify](https://github.com/valentincalomme/slimify), so that people don't download what only we need. `.config/slimify.toml` says what goes: the comments, and the docstrings of private code. Public docstrings stay, because editors show them. The price is that the installed code differs from the repository, so `just build` compares what both wheels offer, and fails if anything is missing.

## Python versions

*Decided.* bmac supports as many versions as is practical, now 3.11 to 3.15. Every one is tested.
