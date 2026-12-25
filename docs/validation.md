# Validation

`build`, `check` and `validate` refuse a file with errors and say exactly where each one is,
as a path into the source: `items[1].items[0].url` is the URL of the first entry of the
second top-level item.

```yaml title="invalid.yaml"
--8<-- "tests/usage/files/invalid.yaml"
```

```console title="bmac validate invalid.yaml"
--8<-- "tests/usage/files/invalid.txt"
```

## Rules

| Rule | Severity |
| --- | --- |
| Unknown key, missing `title` or `url`, wrong type | error |
| URL without a scheme | error |
| URL scheme outside http, https, ftp, file, mailto, about and `allow_schemes` | error |
| `javascript:` bookmarklet | warning |
| Same URL twice | error, or warning with `allow_duplicates: true` |
| Empty folder | error |
| More than one `toolbar: true` folder, or a nested one | error |

Warnings are printed but don't fail the command.
