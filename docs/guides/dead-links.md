# Find dead links

`bmac links` checks that every URL in your bookmarks still answers. It needs an extra:

```sh
uv tool install 'bmac[links]'
--8<-- "tests/usage/files/commands.sh:links"
```

bmac first checks the file itself, and then starts [deadlink](https://pypi.org/project/deadlink/) with your bookmarks. You see the output of deadlink, and get its exit code.

!!! note "deadlink is not open source"

    It is a separate program, and bmac only starts it. That is why it isn't installed by default. A checker of our own [may replace it](https://github.com/valentincalomme/bmac/issues/25).

To change how long it waits, which sites it skips or what it remembers, edit the settings of deadlink in `~/.config/deadlink/deadlink.toml`.

A site can be down for an hour. So run this once a week rather than on every pull request, or one broken site stops everyone's work.
