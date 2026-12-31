# Validation

`build`, `check` and `validate` refuse a file with errors. They print a warning, and carry on.

## Rules

| Rule | Result |
| --- | --- |
| Unknown key, missing `title` or `url`, or a value of the wrong type | Error |
| Key that appears twice in the same place | Error |
| Entry that is not a bookmark, a folder or a separator, or has both `url` and `items` | Error |
| Tag that is empty or has a comma, or a name in `attrs` that [can't be there](format.md#attributes-of-one-browser) | Error |
| Both `items` and `bookmarks`, or a `toolbar_folder` that isn't at the top level | Error |
| `include` of a file that bmac [can't use](../guides/several-files.md) | Error |
| URL without a scheme, such as `docs.example.org` | Error |
| URL with a scheme besides http, https, ftp, file, mailto and about, or besides those in `rules.schemes` | Error |
| `javascript:` URL | Warning, unless `rules.schemes` is set |
| URL that matches `rules.block_urls`, or nothing in `rules.allow_urls` | Error |
| Pattern in those lists that bmac can't read | Error |
| `rules.schemes` without any scheme, or with more than its name, such as `https:` | Error |
| URL that appears twice, also when it is [written differently](#the-same-url-written-differently) | Error, or what `rules.duplicates` says |
| Bookmark without a key that `rules.require` lists | Error |
| Blank `title` | Warning |
| Empty folder | Error |
| More than one folder with `toolbar: true`, or one inside another folder | Error |

The `rules` of a folder count for what is in it, [instead of those of the file](../guides/rules.md#set-rules-for-one-folder).

## The same URL, written differently

Two URLs are the same if a browser turns them into the same one when it opens them. bmac ignores these differences:

| Difference | Example |
| --- | --- |
| Capitals in the scheme and the host | `HTTPS://Example.org/docs` and `https://example.org/docs` |
| A slash after the host | `https://example.org` and `https://example.org/` |
| The usual port: 80 for http, 443 for https and 21 for ftp | `https://example.org:443/docs` and `https://example.org/docs` |
| `.` and `..` in the path | `https://example.org/blog/../docs` and `https://example.org/docs` |

Anything else can be another page, so it counts as another URL: http and https, `www.`, a slash at the end of a path, capitals in the path, the query, and the part after `#`. With `rules.duplicates_ignore`, you can [ignore some of these](../guides/rules.md#find-more-duplicates) too.

This is only for comparing. The HTML has each URL as you wrote it.

## Read a message

```yaml title="invalid.yaml"
--8<-- "tests/usage/files/invalid.yaml"
```

```console
$ bmac validate invalid.yaml
--8<-- "tests/usage/files/invalid.txt"
```

Each message names the file, says whether it is an error or a warning, and then gives the place. Counting starts at 0, so `items[1].items[0].url` is the URL of the first entry in the second item at the top level. If the file includes others, the message also [names the file with the mistake](../guides/several-files.md#find-a-mistake-in-an-included-file).

bmac first checks what you wrote, one entry at a time. Only if all of that is right does it look at the collection, for duplicates, empty folders and the other `rules`. So you can get new messages after you correct the first ones.

## Examples of mistakes

### Values that can't be used

```yaml title="mistakes.yaml"
--8<-- "tests/usage/files/mistakes.yaml"
```

```console
$ bmac validate mistakes.yaml
--8<-- "tests/usage/files/mistakes.txt"
```

Add `https://` to the first, write the tags as `[python, lint]`, and use the key `icon` instead of `attrs`.

### Entries that bmac doesn't recognize

```yaml title="shapes.yaml"
--8<-- "tests/usage/files/shapes.yaml"
```

```console
$ bmac validate shapes.yaml
--8<-- "tests/usage/files/shapes.txt"
```

The first has no `url`. The second is a short form with [the name of a key](format.md#entries) as its title. The third is a bookmark and a folder at once, and the last needs a title.

### A flat list

```yaml title="flat-mistakes.yaml"
--8<-- "tests/usage/files/flat-mistakes.yaml"
```

```console
$ bmac validate flat-mistakes.yaml
--8<-- "tests/usage/files/flat-mistakes.txt"
```

A flat list has only bookmarks, so there is no place for a separator. `toolbar_folder` has to name a folder at the top level, so only `Python` would work here.

### Settings of the first release

`allow_duplicates` and `allow_schemes` from 0.1.0rc0 are now part of [`rules`](../guides/rules.md). bmac refuses the old names, and says what to write instead.
