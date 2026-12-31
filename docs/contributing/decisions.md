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

### URLs are compared, not corrected

*Working choice.* bmac finds the same URL written in two ways, but builds each one as you wrote it. `bmac fmt --urls` can rewrite the source, where the change is visible in a diff. Only differences that a browser removes by itself are ignored, so two different pages never count as one. The price is that `www.` and `http` can hide a duplicate, unless the file has `duplicates_ignore`.

### The closest folder decides, rule by rule

*Working choice.* A folder replaces the rules that it names, and follows what is around it for the rest. A list is replaced as a whole, so there is only one place to look for its value. The price is that adding one site to a list means repeating the others.

### An included file can't relax the rules

*Working choice.* Only the `rules` in the file that you build count. Someone who edits a part can then never loosen what the whole collection promises. The price is that the main file has to repeat an exception that a part needs.

## The output

### The same source always gives the same bytes

*Working choice.* `bmac check` compares the built file with what a build would write, and a diff only shows real changes. So the output never holds the time of the build.

### No folder around everything by default

*Decided.* A build has the folders that you wrote, and no others. The price is that you delete an earlier import one item at a time, unless you use `--root`.

### The output goes next to the source

*Decided.* Without `--output` or an `output` setting, `team.yaml` becomes `team.html` in the same folder.

## Dependencies

### Dead links are found by another program

*Decided* for now. Checking links well takes a lot: retries, limits for each site, and exceptions. [lychee](https://lychee.cli.rs) is open source, does all of that, and also checks this site. It is an optional extra, because it is a separate program of up to 80 MB that most people don't need. The price is that its messages name the URL, and not the place in the bookmark file.

### Writing TOML needs an extra

*Working choice.* Python can read TOML by itself, but not write it. Most people only read it, so `tomli-w` is only installed for those who ask.

## Releases

### The wheel is slimmed

*Decided.* `just build` runs [slimify](https://github.com/valentincalomme/slimify), so that people don't download what only we need. `.config/slimify.toml` says what goes: the comments, and the docstrings of private code. Public docstrings stay, because editors show them. The price is that the installed code differs from the repository, so `just build` compares what both wheels offer, and fails if anything is missing.

### Instructions for agents are in the package

*Working choice.* The skill in `src/bmac/.agents/skills/bmac` is installed with bmac, so it describes the version that someone has, and an agent can read it without internet. A link to this site would show the newest version only. `bmac skill` copies it to a project, as `fiche skill` does. The format is that of [Agent Skills](https://agentskills.io), and the place in the package that of [Library Skills](https://library-skills.io), which FastAPI and Typer use too. The price is a few kilobytes in every install, and a text that repeats part of the documentation. So `tests/usage/test_skill.py` runs what it shows.

## Python versions

*Decided.* bmac supports as many versions as is practical, now 3.11 to 3.15. Every one is tested.
