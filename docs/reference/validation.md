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
| URL that appears twice | Error, or what `rules.duplicates` says |
| Blank `title` | Warning |
| URL that only differs from an earlier one in the capitals of the host, or a slash after it | Warning, or nothing with `rules.duplicates: allow` |
| Empty folder | Error |
| More than one folder with `toolbar: true`, or one inside another folder | Error |

## Read a message

```yaml title="invalid.yaml"
--8<-- "tests/usage/files/invalid.yaml"
```

```console
$ bmac validate invalid.yaml
--8<-- "tests/usage/files/invalid.txt"
```

Each message names the file, says whether it is an error or a warning, and then gives the place. Counting starts at 0, so `items[1].items[0].url` is the URL of the first entry in the second item at the top level.
