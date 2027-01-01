# Set rules

bmac checks every bookmark, and refuses to build a file with errors. With `rules` at the top of a bookmark file, you decide what counts as an error:

| You want to | Rule |
| --- | --- |
| [Have the same URL in two places](#allow-duplicates) | `duplicates` |
| [Find duplicates with small differences](#find-more-duplicates) | `duplicates_ignore` |
| [Accept only https, or the links of an app](#choose-the-kinds-of-urls) | `schemes` |
| [Limit bookmarks to some sites, or keep some out](#allow-or-block-sites) | `allow_urls` and `block_urls` |
| [Have a description for every bookmark](#require-a-description) | `require` |

Each of these can also count [for one folder](#set-rules-for-one-folder) only.

They work the same in YAML, TOML and JSON, and in a [flat list](organizing.md#use-a-flat-list). `build`, `check` and `validate` all follow them, so a [hook or CI](automate.md) does too. If a file [includes others](several-files.md#build-a-part-by-itself), only the rules of the main file count.

## Allow duplicates

A URL that appears twice is often a mistake, so it is an error. It doesn't have to be written the same way. In this file, all three URLs open the same page:

```yaml title="duplicates.yaml"
--8<-- "tests/usage/files/duplicates.yaml"
```

```console
$ bmac validate duplicates.yaml
--8<-- "tests/usage/files/duplicates.txt"
```

Sometimes you want a bookmark in two folders. Choose how strict bmac is:

| `duplicates` | What happens |
| --- | --- |
| `error` | The file isn't built. This is the default |
| `warning` | The file is built, and you see a message for each duplicate |
| `allow` | The file is built, without a message |

```yaml title="duplicates-warning.yaml" hl_lines="1 2"
--8<-- "tests/usage/files/duplicates-warning.yaml"
```

```console
$ bmac validate duplicates-warning.yaml
--8<-- "tests/usage/files/duplicates-warning.txt"
```

bmac only ignores differences that a browser ignores too. `http` and `https`, or an address with and without `www.`, count as different URLs, unless you [say otherwise](#find-more-duplicates). [Validation](../reference/validation.md#the-same-url-written-differently) has the full list. The HTML always has each URL as you wrote it.

### Find more duplicates

A link from a newsletter or a chat often has extra parts, and still opens the page that you already have. `duplicates_ignore` names the differences that don't matter to you:

```yaml title="same-page.yaml"
--8<-- "tests/usage/files/same-page.yaml"
```

```console
$ bmac validate same-page.yaml
--8<-- "tests/usage/files/same-page.txt"
```

| Value | What counts as the same URL |
| --- | --- |
| `http` | `http://example.org` and `https://example.org` |
| `www` | With and without `www.` |
| `trailing_slash` | `/guide` and `/guide/` |
| `fragment` | With and without `#chapter-2` |
| `tracking` | With and without `gclid`, `fbclid` and everything that starts with `utm_` after the question mark |

You can name several, and they then work together. They only apply to http and https. Everything else still makes another URL, such as another subdomain, port or search term. What happens to the duplicates that this finds is up to [`duplicates`](#allow-duplicates).

On some sites, these are different pages. So nothing is ignored unless you ask for it, and bmac never rewrites a URL this way. Think twice about `fragment` if you bookmark chapters of a long page, or sites that put the whole address after the `#`.

### Write every URL the same way

`bmac fmt --urls` removes those differences from a YAML file, so that everyone's URLs look the same. It needs `bmac[fmt]`.

=== "Before"

    ```yaml title="spelling.yaml"
    --8<-- "tests/usage/files/spelling.yaml"
    ```

=== "After"

    ```yaml title="spelling.yaml"
    --8<-- "tests/usage/files/spelling-fixed.yaml"
    ```

```console
$ bmac fmt --urls spelling.yaml
formatted spelling.yaml
```

Your browser makes the same changes when it opens a URL, so this can't break a link. Comments and quotes stay. Duplicates stay too, because only you know which one to remove.

To do this with every commit, add the option to the [hook](automate.md#build-with-every-commit):

```yaml title=".pre-commit-config.yaml"
--8<-- "tests/usage/files/urls-hook.yaml"
```

## Choose the kinds of URLs

The part before the colon of a URL is its scheme. To accept nothing but https, list only that one:

```yaml title="https-only.yaml"
--8<-- "tests/usage/files/https-only.yaml"
```

```console
$ bmac validate https-only.yaml
--8<-- "tests/usage/files/https-only.txt"
```

Some apps have links of their own, such as `obsidian://`. Your list replaces the default one, so name the usual schemes that you need as well:

```yaml
rules:
  schemes: [http, https, obsidian]
```

Without this rule, bmac accepts http, https, ftp, file, mailto and about. It also accepts a `javascript:` URL, with a warning. With your own list, that needs to be in it too.

## Allow or block sites

A team can limit where its bookmarks lead:

```yaml title="team-rules.yaml"
--8<-- "tests/usage/files/team-rules.yaml"
```

```console
$ bmac validate team-rules.yaml
--8<-- "tests/usage/files/team-rules.txt"
```

<img alt="A terminal, where bmac validate refuses three bookmarks of team-rules.yaml and names the rule for each" src="../assets/recordings/validate.gif">

- With `allow_urls`, every URL has to match one of the patterns.
- A URL that matches one in `block_urls` is refused, even if `allow_urls` accepts it.
- `example.org` includes its subdomains, such as `docs.example.org`.
- `github.com/acme` includes everything below that page, but not `github.com/acme-fans`.
- `*?*token=*` finds a word in the part after the question mark, on every site. For example, to keep out links that hold a key.

[URL patterns](../reference/format.md#url-patterns) explains everything that a pattern can do. To block a few sites and accept all others, leave out `allow_urls`.

These rules catch mistakes. They can't stop a site from sending a visitor on to another one.

## Require a description

In a shared collection, a title often isn't enough to know what a link is for. This rule asks everyone to explain it:

```yaml title="descriptions.yaml"
--8<-- "tests/usage/files/descriptions.yaml"
```

```console
$ bmac validate descriptions.yaml
--8<-- "tests/usage/files/descriptions.txt"
```

The short form `Pydantic: https://docs.pydantic.dev` has no room for a description, so write that bookmark in full, as the first one.

`require` accepts `description` and `tags`, so `require: [description, tags]` asks for both. It is only about bookmarks. Folders never need a description.

## Set rules for one folder

A folder can have `rules` too. Here, the whole file accepts only https and asks for descriptions. Favourites is a list of shortcuts, so it needs no descriptions and may repeat a URL from elsewhere:

```yaml title="folder-rules.yaml" hl_lines="6 7 8"
--8<-- "tests/usage/files/folder-rules.yaml"
```

```console
$ bmac validate folder-rules.yaml
--8<-- "tests/usage/files/folder-rules.txt"
```

A folder follows the rules around it, and replaces only those that it names. So `schemes` still counts in Favourites, which is why the printer is refused. The same goes for a folder in a folder.

It also works the other way around. Only this folder is limited to one site:

```yaml title="strict-folder.yaml" hl_lines="3 4"
--8<-- "tests/usage/files/strict-folder.yaml"
```

```console
$ bmac validate strict-folder.yaml
--8<-- "tests/usage/files/strict-folder.txt"
```

The message says which folder has the rule. Counting starts at 0, so `items[0]` is the first one.

### Replace a list or switch it off

A list replaces the whole list from around it. To add one site to `allow_urls` in a folder, repeat the others.

An empty list switches a rule off: `require: []` asks for nothing, `allow_urls: []` accepts every site, `block_urls: []` blocks none, and `duplicates_ignore: []` ignores no differences. `schemes` can't be empty, because then no URL would be accepted.

A rule with nothing after the colon counts as not there, so the folder follows what is around it. The HTML never has any rules, so a file that you convert from an export has none.

### Duplicates in two folders

If a URL is in two folders with different rules, the more relaxed one counts, whichever comes first:

| One folder | The other | Result |
| --- | --- | --- |
| `error` | `error` | Error |
| `error` | `warning` | Warning |
| `error` or `warning` | `allow` | Nothing |

So `duplicates: allow` on a folder lets it repeat anything. With `duplicates: error` on a folder in a file that has `warning`, only copies inside that folder are errors. A difference in `duplicates_ignore` is ignored if both folders have it.

### Rules and included files

To give the bookmarks of [another file](several-files.md) rules of their own, put the `include` in a folder with `rules`:

```yaml
items:
  - title: Python
    rules:
      require: [description]
    items:
      - include: python.yaml
```

The `rules` inside `python.yaml`, also those on its folders, count only when you build that file by itself. So an included file can never relax the rules of the main one.

A [flat list](organizing.md#use-a-flat-list) has no place for the rules of a folder. It can only have them for the whole file.
