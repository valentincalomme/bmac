# Update your browser

Browsers never merge an import with the bookmarks you have. They add it next to them. So updating means deleting the earlier import, and importing the new file.

## See what will change

Keep the HTML that you imported last, and compare it with your bookmarks:

```console
$ bmac diff last-import.html bookmarks.yaml
--8<-- "tests/usage/files/diff.txt"
```

A `+` is new, a `-` is gone, and a `~` has another title or folder. Bookmarks are matched by their URL, so changing only the order doesn't count. Tags, descriptions, dates and separators aren't compared. If a URL is there twice, only the first one counts. Without any difference, it prints `no changes`.

After a build, you can see that the new HTML has all of it:

<img alt="A terminal, where bmac diff lists four changes since the last import, and no changes after a build" src="../assets/recordings/diff.gif">

The exit code is 1 when something changed, so a script can use it too.

## Replace everything in one step

By default, a build has the folders that you wrote and no others. Deleting an earlier import then takes a step for each of them. Put everything in one folder instead:

```console
$ bmac build bookmarks.yaml --root "Team"
bookmarks.yaml: warning: items[0]: 'Python' won't be the toolbar, because it goes in the folder 'Team'
wrote bookmarks.html
```

Now you delete one folder, "Team", and import the file again. To do this in every build, add `root: Team` to the bookmark file.

To see what changed since such an import, give `diff` the same folder. Otherwise every bookmark seems to have moved. With `root` in the file, that happens by itself:

```console
$ bmac diff bookmarks.html bookmarks.yaml --root "Team"
no changes
```

The warning is about a folder with `toolbar: true`. Inside "Team", a browser can't use it as the bookmarks bar, so bmac builds it as an ordinary folder.
