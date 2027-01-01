# In the guide about several files: build a file that includes another.

Output site/assets/recordings/build.gif

Set Height 500
Source docs/recordings/settings.tape

Sleep 500ms
Type `cat split/bookmarks.yaml`
Sleep 300ms
Enter
Wait+Screen /include: python\.yaml/
Sleep 3s

Sleep 500ms
Type `bmac build split/bookmarks.yaml`
Sleep 300ms
Enter
Wait+Screen /wrote split/
Sleep 1.5s

Sleep 500ms
Type `bmac build split/bookmarks.yaml`
Sleep 300ms
Enter
Wait+Screen /is up to date/
Sleep 5s
