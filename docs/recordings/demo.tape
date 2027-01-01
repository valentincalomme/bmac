# At the top of the README and the home page: check a file, build it, and see what changed.

Output site/assets/recordings/demo.gif

Set Height 400
Source docs/recordings/settings.tape

Sleep 500ms
Type `bmac validate bookmarks.yaml`
Sleep 300ms
Enter
Wait+Screen /is valid/
Sleep 1.5s

Sleep 500ms
Type `bmac build bookmarks.yaml`
Sleep 300ms
Enter
Wait+Screen /wrote bookmarks\.html/
Sleep 1.5s

Sleep 500ms
Type `bmac diff last-import.html bookmarks.yaml`
Sleep 300ms
Enter
Wait+Screen /moved uv/
Sleep 6s
