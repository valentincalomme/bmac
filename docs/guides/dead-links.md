# Find dead links

`bmac links` checks that every URL in your bookmarks still answers. It needs an extra:

```sh
uv tool install 'bmac[links]'
--8<-- "tests/usage/files/commands.sh:links"
```

bmac first checks the file itself, and then gives your bookmarks to [lychee](https://lychee.cli.rs), including those in [files that you include](several-files.md). You see the output of lychee, and get its exit code. It isn't 0 when a link is dead.

lychee lists the URLs that failed, with the reason. Search for the URL in your file to find the bookmark.

Here the second page doesn't exist:

<img alt="A terminal, where bmac links finds two links, of which one answers and the other gives a 404" src="../assets/recordings/links.gif">

To change how long it waits, or which sites it skips, add a file `lychee.toml` to the folder in which you run bmac:

```toml title="lychee.toml"
timeout = 10
exclude = ['^https://intranet\.example/']
```

[This example](https://github.com/lycheeverse/lychee/blob/master/lychee.example.toml) has every setting.

A site can be down for an hour. So run this once a week rather than on every pull request, or one broken site stops everyone's work.
