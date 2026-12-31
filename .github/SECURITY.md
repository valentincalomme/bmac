# Security

## Report a vulnerability

Please don't open an issue for it, because everyone can read those.
[Report it privately](https://github.com/valentincalomme/bmac/security/advisories/new) instead.
You need a GitHub account, and only you and the maintainers can see what you send.

Describe what someone could do with it, and how to repeat it: the command, the version of bmac,
and a small bookmark file if one is needed. Leave out bookmarks that you don't want to share.

We answer in the private report, and work out a fix with you there. Once a version with the fix
is on PyPI, we publish what was wrong, and name you if you want that.

## Which versions get fixes

Only the newest one on PyPI, which can be a trial version such as `0.1.0rc1`. Fixes come in a new
version.

## What counts

bmac reads bookmark files that other people may have written, so such a file should not be able to
do harm. For example, these are vulnerabilities:

- a bookmark file that runs code when bmac reads, checks or converts it
- a title, URL or description that adds HTML of its own to the file that `bmac build` writes

These are not:

- A source file decides with `output:` where `bmac build` writes, and with `include:` which other
  files it reads. Only build sources that you trust.
- A bookmark that leads to a harmful site, or a `javascript:` bookmarklet. bmac warns about
  bookmarklets, but can't tell what a link does.
- `bmac links` starts deadlink, a separate program that visits every URL. Report problems with that
  program to its makers.
