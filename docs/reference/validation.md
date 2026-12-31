# Validation

`build`, `check` and `validate` refuse a file with errors. They print a warning, and carry on.

## Rules

| Rule | Result |
| --- | --- |
| Unknown key, missing `title` or `url`, or a value of the wrong type | Error |
| Key that appears twice in the same place | Error |
| URL without a scheme, such as `docs.example.org` | Error |
| URL with a scheme besides http, https, ftp, file, mailto and about, or besides those in `rules.schemes` | Error |
| `javascript:` URL | Warning, unless `rules.schemes` is set |
| URL that matches `rules.block_urls`, or nothing in `rules.allow_urls` | Error |
| Pattern in those lists that bmac can't read | Error |
| URL that appears twice, also when it is [written differently](#the-same-url-written-differently) | Error, or what `rules.duplicates` says |
| Bookmark without a key that `rules.require` lists | Error |
| Blank `title` | Warning |
| Empty folder | Error |
| More than one folder with `toolbar: true`, or one inside another folder | Error |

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
